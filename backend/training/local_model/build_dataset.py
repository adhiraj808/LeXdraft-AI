"""Builds the fine-tuning data for the offline model. Run it with the backend's own Python:

    python training/local_model/build_dataset.py --out <folder>

The prompts are imported from the app, so the model is trained on exactly what it will be asked.
Every target text must pass the app's own "nothing invented, nothing lost" check, or it is dropped.
"""

import argparse
import json
import random
import re
import sys
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.nlp.advice_knowledge import TOPICS, AnswerLanguage, Topic
from app.nlp.generator.config import labels
from app.nlp.generator.generator import LegalDraftGenerator, facts_messages, prayer_messages, wording_problems
from app.nlp.language import format_date, format_inr
from app.services.advice_service import advice_messages
from training.local_model.questions import FORGERY, NO_NOTES, QUESTIONS
from training.local_model.scenarios import HELD_OUT, SCENARIOS, Fact, Scenario

LANGUAGES: Tuple[AnswerLanguage, ...] = ("en", "hinglish", "hi")
NAMES = [
    ("Suresh Sharma", "सुरेश शर्मा"), ("Anita Verma", "अनीता वर्मा"), ("Imran Khan", "इमरान खान"), ("Vijay Patil", "विजय पाटिल"),
    ("Pooja Nair", "पूजा नायर"), ("Harpreet Singh", "हरप्रीत सिंह"), ("Mahesh Gupta", "महेश गुप्ता"), ("Kavita Joshi", "कविता जोशी"),
    ("Rohit Yadav", "रोहित यादव"), ("Farah Sheikh", "फराह शेख"), ("Deepak Mishra", "दीपक मिश्रा"), ("Lakshmi Reddy", "लक्ष्मी रेड्डी"),
    ("Arjun Mehta", "अर्जुन मेहता"), ("Sunita Devi", "सुनीता देवी"), ("Karan Malhotra", "करण मल्होत्रा"), ("Joseph Thomas", "जोसेफ थॉमस"),
]  # fmt: skip
FIRMS = [("Sharma Traders", "शर्मा ट्रेडर्स"), ("Om Electronics", "ओम इलेक्ट्रॉनिक्स"), ("Bright Tech Pvt Ltd", "ब्राइट टेक प्रा. लि."), ("City Builders", "सिटी बिल्डर्स")]
PLACES = [
    ("Jaipur", "जयपुर"), ("Lucknow", "लखनऊ"), ("Pune", "पुणे"), ("Patna", "पटना"), ("Indore", "इंदौर"), ("Saket, Delhi", "साकेत, दिल्ली"),
    ("Nagpur", "नागपुर"), ("Kanpur", "कानपुर"), ("Bhopal", "भोपाल"), ("Surat", "सूरत"), ("Ranchi", "रांची"), ("Noida", "नोएडा"),
]  # fmt: skip
DURATIONS = [
    ("two months", "2 mahine", "दो महीने"), ("three months", "3 mahine", "तीन महीने"), ("six months", "6 mahine", "छह महीने"),
    ("one year", "ek saal", "एक साल"), ("two years", "2 saal", "दो साल"), ("four years", "4 saal", "चार साल"), ("ten days", "10 din", "दस दिन"),
]  # fmt: skip
VAGUE = [("last month", "pichle mahine", "पिछले महीने"), ("last year", "pichle saal", "पिछले साल"), ("yesterday", "kal", "कल"), ("two weeks ago", "2 hafte pehle", "दो हफ्ते पहले")]
# How people really type Hinglish.
SPELLINGS = {"nahi": "nhi", "mujhe": "muje", "hai": "h", "paise": "paisa", "wapas": "vapas", "cheque": "check", "main": "mai", "raha": "rha", "liye": "lie", "bhi": "b"}


def amount_text(value: int, language: str, rng: random.Random) -> str:
    full = format_inr(value)[4:]
    lakhs, thousands = value / 100_000, value / 1000
    short = f"{lakhs:g} lakh" if lakhs >= 1 else f"{thousands:g} hazaar"
    if language == "hi":
        unit = f"{lakhs:g} लाख" if lakhs >= 1 else f"{thousands:g} हजार"
        return rng.choice([f"{unit} रुपये", f"{full} रुपये", f"₹{full}"])
    if language == "hinglish":
        return rng.choice([short, f"{short} rupaye", f"Rs {full}", f"{value} rupaye", f"{thousands:g}k" if lakhs < 1 else short])
    short = short.replace("hazaar", "thousand")
    return rng.choice([f"Rs. {full}", f"Rs {short}", f"{full} rupees", f"₹{full}"])


class Story:
    """One client's story: the same random choices rendered as input and as formal text."""

    def __init__(self, scenario: Scenario, spoken: AnswerLanguage, rng: random.Random) -> None:
        self.s, self.spoken, self.rng = scenario, spoken, rng
        self.lang = LANGUAGES.index(spoken)
        firm = scenario.id in ("salary", "consumer", "goods", "gratuity") and rng.random() < 0.7
        self.named = rng.random() < 0.7 and scenario.id not in ("electricity", "school")
        self.other = rng.choice(FIRMS if firm else NAMES)
        self.client = rng.choice([n for n in NAMES if n != self.other]) if rng.random() < 0.7 else None
        self.item = rng.choice(scenario.items) if scenario.items else ("", "", "", "")
        self.place, self.dur = rng.choice(PLACES), rng.choice(DURATIONS)
        big = scenario.id not in ("deposit", "eviction", "salary", "maintenance", "consumer", "electricity")
        first = rng.choice([75_000, 1_50_000, 2_00_000, 3_50_000, 5_00_000, 8_00_000, 12_00_000] if big else [8_000, 12_000, 15_000, 25_000, 40_000, 60_000])
        self.amounts = (first, rng.choice([a for a in (5_000, 10_000, 20_000, 30_000, 50_000, 1_00_000) if a < first] or [2_000]))
        self.dates = self._dates()
        self.index = {id(fact): rng.randrange(8) for fact in (*scenario.opening, *scenario.facts, *scenario.reliefs)}

    def _dates(self) -> List[object]:
        rng, year = self.rng, self.rng.randint(2021, 2026)
        month = rng.randint(1, 10)
        first = rng.choice(VAGUE) if rng.random() < 0.2 else (year, month, rng.randint(1, 28) if rng.random() < 0.75 else 0)
        return [first, (year, month + rng.randint(1, 2), rng.randint(1, 28))]

    def _when(self, which: int, column: int) -> str:
        date = self.dates[which]
        if isinstance(date[0], str):  # type: ignore[index]
            return date[column]  # type: ignore[index]
        day = date[2]  # type: ignore[index]
        numeric = column < 3 and day and self.index[id(self.s.opening[0])] % 3 == 0
        text = f"{day:02d}/{date[1]:02d}/{date[0]}" if numeric else format_date(date, "hi" if column == 2 else "en")  # type: ignore[index,arg-type]
        if column == 0:
            return f"{'on' if day else 'in'} {text}"
        return f"{text} {('ko' if day else 'mein') if column == 1 else ('को' if day else 'में')}"

    def spoken_text(self, facts: List[Fact], joiner: str = " ") -> str:
        amounts = [amount_text(a, self.spoken, self.rng) for a in self.amounts]
        name = self.other[1 if self.spoken == "hi" else 0] if self.named else self.s.who[self.lang]
        values = {
            "r": name, "amt": amounts[0], "amt2": amounts[1], "when": self._when(0, self.lang), "when2": self._when(1, self.lang),
            "dur": self.dur[self.lang], "place": self.place[1 if self.spoken == "hi" else 0], "item": self.item[self.lang],
            "since": "2019",
        }  # fmt: skip
        sentences = []
        for fact in facts:
            variants = fact[self.lang].split("|")
            text = variants[self.index[id(fact)] % len(variants)].format(**values)
            sentences.append(text[0].upper() + text[1:] if joiner == " " else text)
        return self._messy(joiner.join(sentences))

    def _messy(self, text: str) -> str:
        if self.spoken == "hinglish" and self.rng.random() < 0.4:
            text = " ".join(SPELLINGS.get(w, w) if self.rng.random() < 0.6 else w for w in text.split(" "))
        if self.spoken != "hi" and self.rng.random() < 0.25:
            text = text.lower()
            if self.rng.random() < 0.5:
                text = re.sub(r"\.(?=\s|$)", "", text)
        return text

    def formal(self, facts: List[Fact], language: str) -> str:
        words = labels(self.s.case_type, language)  # type: ignore[arg-type]
        hi = language == "hi"
        column = 2 if hi else 0
        saved, self.index[id(self.s.opening[0])] = self.index[id(self.s.opening[0])], 1  # never 05/03/2024 in a pleading
        values = {
            "P": words["p_label"], "R": words["r_label"], "amt": format_inr(self.amounts[0], language), "amt2": format_inr(self.amounts[1], language),
            "when": self._when(0, column), "when2": self._when(1, column), "dur": self.dur[column], "place": self.place[1 if hi else 0],
            "item": self.item[2 if hi else 3], "since": "2019",
        }  # fmt: skip
        self.index[id(self.s.opening[0])] = saved
        lines = []
        for fact in facts:
            spoken, written = fact[self.lang].split("|"), fact[4 if hi else 3].split("|")
            lines.append(written[(self.index[id(fact)] % len(spoken)) % len(written)].format(**values))
        return "\n".join(lines)


def drafting_example(scenario: Scenario, rng: random.Random, task: str, spoken: AnswerLanguage, language: str) -> Dict:
    story = Story(scenario, spoken, rng)
    count = rng.randint(1, min(5, len(scenario.facts)))
    chosen = sorted(rng.sample(range(len(scenario.facts)), count))
    facts = [scenario.opening[0], *(scenario.facts[i] for i in chosen)]
    told = story.spoken_text(facts)
    # The app spells names in the script of the draft.
    script = 1 if language == "hi" and spoken == "hi" else 0
    p = story.client[script] if story.client else ""
    r = story.other[script] if story.named else ""
    context = {"case_type": scenario.case_type, "language": language, "description": told, "petitioner_name": p, "respondent_name": r}
    if task == "facts":
        messages = facts_messages(told, scenario.case_type, language, p, r)  # type: ignore[arg-type]
        target, must_keep = story.formal(facts, language), told
    else:
        reliefs = rng.sample(scenario.reliefs, rng.randint(1, len(scenario.reliefs)))
        must_keep = story.spoken_text(reliefs, joiner=", ")
        context["relief_sought"] = must_keep
        messages = prayer_messages(must_keep, told, scenario.case_type, language)  # type: ignore[arg-type]
        target = story.formal(reliefs, language)
    prepared = LegalDraftGenerator._prepare(context)
    return {
        "task": task, "scenario": scenario.id, "spoken": spoken, "language": language,
        "messages": messages, "target": target, "user_text": prepared["user_text"], "must_keep": must_keep,
    }  # fmt: skip


def problems_of(example: Dict, text: str) -> List[str]:
    """What the app itself would object to in this text."""
    context = {"language": example["language"], "user_text": example["user_text"]}
    section = "complaint_body" if example["task"] == "facts" else "prayer"
    case_type = next(scenario.case_type for scenario in (*SCENARIOS, *HELD_OUT) if scenario.id == example["scenario"])
    return LegalDraftGenerator._check(context, must_keep=example["must_keep"])(text) + wording_problems(
        section, text, case_type, example["language"], example["must_keep"]
    )


def advice_answer(topic: Topic, language: AnswerLanguage, rng: random.Random) -> str:
    note = topic.notes[language]
    steps = list(note.steps)
    first = rng.randint(2, 3)
    parts = [note.summary, " ".join(steps[:first])]
    if len(steps) > first and rng.random() < 0.7:
        parts.append(" ".join(steps[first:]))
    return "\n\n".join(parts)


def advice_examples(rng: random.Random) -> Iterator[Dict]:
    for topic in TOPICS:
        for language, questions in zip(LANGUAGES, QUESTIONS[topic.id]):
            for question in questions:
                yield _advice(question, topic, language, advice_answer(topic, language, rng))
    for language, pairs in zip(LANGUAGES, NO_NOTES):
        for question, answer in pairs:
            yield _advice(question, None, language, answer)
    for language, pairs in zip(LANGUAGES, FORGERY):
        for question, answer in pairs:
            yield _advice(question, None, language, answer)


def _advice(question: str, topic: Optional[Topic], language: AnswerLanguage, answer: str) -> Dict:
    return {
        "task": "advice", "scenario": topic.id if topic else "none", "spoken": language, "language": language,
        "messages": advice_messages(question, topic, language), "target": answer,
    }  # fmt: skip


def build(seed: int, rounds: int) -> Tuple[List[Dict], List[Dict], int]:
    rng = random.Random(seed)  # noqa: S311
    train: List[Dict] = []
    seen, dropped = set(), 0
    for _ in range(rounds):
        for scenario in SCENARIOS:
            for spoken in LANGUAGES:
                for task, language in (("facts", "en"), ("facts", "hi"), ("prayer", rng.choice(["en", "hi"]))):
                    example = drafting_example(scenario, rng, task, spoken, language)
                    key = example["messages"][1]["content"] + language
                    if key in seen:
                        continue
                    seen.add(key)
                    if problems_of(example, example["target"]):
                        dropped += 1
                        continue
                    train.append(example)
    train += list(advice_examples(rng))
    rng.shuffle(train)

    held = random.Random(seed + 1)  # noqa: S311
    tests = [
        {**drafting_example(scenario, held, task, spoken, language), "target": ""}
        for scenario in HELD_OUT
        for spoken in LANGUAGES
        for task in ("facts", "prayer")
        for language in ("en", "hi")
    ]
    return train, tests, dropped


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--rounds", type=int, default=13, help="stories per scenario, language and task")
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    train, tests, dropped = build(args.seed, args.rounds)
    for name, rows in (("train", train), ("test", tests)):
        with open(args.out / f"{name}.jsonl", "w", encoding="utf-8") as file:
            file.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    print(f"{len(train)} training examples ({dropped} dropped by the check), {len(tests)} held-out prompts in {args.out}")


if __name__ == "__main__":
    main()
