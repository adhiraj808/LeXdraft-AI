"""Legal draft generator: fixed legal format, with the facts and the prayer worded by AI."""

import logging
import re
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.nlp.generator.config import (
    AI_SECTIONS,
    CASE_TYPE_CONFIG,
    DEFAULT_CASE_TYPE,
    SECTION_ORDER,
    DraftLanguage,
    labels,
    use_labels,
)
from app.nlp.generator.engine import Check, EngineChoice, Written, WritingEngine, get_engine
from app.nlp.generator.template import TemplateGenerator, split_particulars
from app.nlp.grounding import find_unsupported
from app.nlp.language import (
    FIRST_PERSON,
    LANGUAGE_NAMES,
    amounts_in,
    dates_in,
    detect_language,
    format_date,
    format_inr,
    in_own_words,
    normalize,
    romanize_name,
    with_hindi_months,
    without_introduction,
)
from app.nlp.parties import Sides, roles, roles_swapped

logger = logging.getLogger(__name__)

_MARKER_RE = re.compile(r"\[TO BE CONFIRMED: ([^\]]+)\]")
_LIST_PREFIX_RE = re.compile(r"^\s*(?:[-*•]|\(?\d{1,2}[.)]|\([a-z]\)|[a-z][.)])\s+", re.IGNORECASE)
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_LATIN_RE = re.compile(r"[A-Za-z]")
# Things models put around the text we ask for: "the वादी", and the opening the template already has.
_STRAY_THE_RE = re.compile(r"\bthe\s+(?=[\u0900-\u097F])", re.IGNORECASE)
_GRANT_TO_DO_RE = re.compile(r"^grant\s+(?=the\s+(?:Defendant|Accused|Respondent|Management)\s+to\s)", re.IGNORECASE)
# "[Date]", "[Insert amount]": blanks are the app's job, and it marks them [TO BE CONFIRMED: ...].
_OWN_BLANK_RE = re.compile(r"\[(?!TO BE CONFIRMED)[^\]\n]*[^\W\d][^\]\n]*\]")
_PLEASED_RE = re.compile(r"^(?:that\s+)?this\s+hon['’]?ble\s+court\s+may\s+(?:\w+\s+)?be\s+pleased\s+to\s+", re.IGNORECASE)

# A small local model gets the same instructions it was fine-tuned on (training/local_model), so
# keep these prompts and that folder's build_dataset.py in step: it imports them from here.
FACTS_SYSTEM = (
    "You draft Indian court pleadings. Rewrite the client's facts as formal numbered paragraphs in {language}. "
    "Use only what the client said: never add a name, date, amount, document, bank, notice, law or event. "
    'Call the client "the {p_label}" and the other side "the {r_label}". Output only the paragraphs.'
)
PRAYER_SYSTEM = (
    "You draft Indian court pleadings. Write the reliefs the client asks for as formal prayer items in {language}, "
    "one per line, {form}. Call the client \"the {p_label}\" and the other side \"the {r_label}\". "
    "Use only the reliefs the client asked for: never add an amount, interest rate, law or relief. "
    "Output only the items."
)
_PRAYER_FORM = {
    "en": "each completing the sentence \"this Hon'ble Court may be pleased to\"",
    "hi": 'each a full request ending in "जाए" or "जाएं"',
}
# A large model takes the short prompts above too literally: told never to add an amount, it drops the client's own.
CLOUD_FACTS_SYSTEM = (
    "You draft Indian court pleadings. Turn the client's account into the facts section of a pleading in formal "
    "{language}: numbered paragraphs, each beginning with \"{opening}\".\n"
    "- Refer to the client as {p_label} and to the other side as {r_label}. Keep straight who did what to whom.\n"
    "- Write names exactly as they are given above the client's account, in the same letters.\n"
    "- Keep everything the client told you: every name, date, amount, place and event must be in your text.\n"
    "- Add nothing the client did not tell you: no other name, date, amount, document, bank, notice, law or event.\n"
    "- Output only the paragraphs."
)
CLOUD_PRAYER_SYSTEM = (
    "You draft Indian court pleadings. Write what the client asks for as prayer items in formal {language}, one per line.\n"
    "- Refer to the client as {p_label} and to the other side as {r_label}. Keep straight who owes what to whom.\n"
    "- {form}\n"
    "- Write only the reliefs the client asks for. You may use an amount or date from the facts, but no other, and "
    "never add interest, a law or another relief.\n"
    "- Output only the items, without numbers."
)
_CLOUD_OPENING = {"en": "That", "hi": "यह कि"}
_CLOUD_PRAYER_FORM = {
    "en": 'Each item starts with a verb, such as "direct", "grant" or "declare".',
    "hi": 'Each item is a full request, for example "प्रतिवादी को ... लौटाने का आदेश दिया जाए".',
}
EDIT_SYSTEM = (
    "You edit one section of an Indian court pleading in {language}. Apply the client's instruction to the section "
    "and keep everything else as it is, including every [TO BE CONFIRMED: ...] marker. "
    "Never add a name, date, amount, document, law or event that is not in the section, the facts or the instruction. "
    "Output only the new section text, without markdown."
)


def draft_language_name(language: DraftLanguage) -> str:
    return LANGUAGE_NAMES[language]


def facts_messages(facts: str, case_type: str, language: DraftLanguage, p: str = "", r: str = "") -> List[Dict[str, str]]:
    words = labels(case_type, language)
    system = FACTS_SYSTEM.format(language=draft_language_name(language), **{k: words[k] for k in ("p_label", "r_label")})
    user = f"Client: {p or 'not given'}\nOther side: {r or 'not given'}\nFacts: {facts}"
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def _roles(ctx: Dict) -> Sides:
    """Landlord or tenant, husband or wife: needed only when no name tells the sides apart."""
    if ctx.get("petitioner_name") or ctx.get("respondent_name"):
        return None, None
    return roles(ctx.get("description") or "")


def cloud_messages(section: str, ctx: Dict, facts: str) -> List[Dict[str, str]]:
    """The request to a large model for the facts (complaint_body) or the prayer."""
    language: DraftLanguage = ctx["language"]
    words = labels(ctx["case_type"], language)
    article = "the " if language == "en" else ""
    system = (CLOUD_FACTS_SYSTEM if section == "complaint_body" else CLOUD_PRAYER_SYSTEM).format(
        language=draft_language_name(language),
        opening=_CLOUD_OPENING[language],
        form=_CLOUD_PRAYER_FORM[language],
        p_label=f'"{article}{words["p_label"]}"',
        r_label=f'"{article}{words["r_label"]}"',
    )
    client, other = _roles(ctx)
    user = (
        f"The client ({words['p_label']}): {ctx.get('petitioner_name') or 'name not given'}{f', the {client}' if client else ''}\n"
        f"The other side ({words['r_label']}): {ctx.get('respondent_name') or 'name not given'}{f', the {other}' if other else ''}\n"
        f"The client's account: {facts}"
    )
    if section == "prayer":
        user += f"\nWhat the client asks for: {ctx['relief_sought']}"
        asked = requests_in(ctx["relief_sought"])
        if len(asked) > 1:
            # Smaller models answer the first request and forget the rest.
            user += "\nWrite an item for each of these and leave none out: " + " ".join(f"({n}) {part}" for n, part in enumerate(asked, 1))
        if ctx.get("rag_context"):
            user += f"\n\nLaw notes (background only, never copy facts or amounts from them):\n{ctx['rag_context']}"
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def prayer_messages(relief: str, facts: str, case_type: str, language: DraftLanguage) -> List[Dict[str, str]]:
    words = labels(case_type, language)
    system = PRAYER_SYSTEM.format(
        language=draft_language_name(language), form=_PRAYER_FORM[language], p_label=words["p_label"], r_label=words["r_label"]
    )
    user = f"Reliefs asked for: {relief}\nFacts: {facts}"
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]


# A pleading speaks about the client, not as the client. Small models tend to copy the client's own sentences.
# One of these is enough: none is an English word or a usual name.
_HINGLISH_LEFTOVER_RE = re.compile(
    r"\b(?:mera|meri|mujhe|maine|nahin?|nhi|aur|chahiye|hai|hain|wapas|vapas|karwao|dilwao|hatwao|karo|diya|kiya)\b", re.IGNORECASE
)
_QUOTED_RE = re.compile(r"[\"“][^\"”]*[\"”]")
_ONE_RELIEF_RE = re.compile(r",(?!\d)|[;\n।]|\b(?:and|aur)\b|(?<!\S)(?:और|तथा|एवं)(?!\S)|\.(?=\s)", re.IGNORECASE)

# "..., yahi chahiye", "please", "that is all I want": no request of their own.
_NO_REQUEST_RE = re.compile(
    r"\b(?:yahi|yehi|yeh?|bas|sab|please|plz|kripya|mujhe|hume|chahiye|chahie|hai|that|this|is|all|only|i|we|want|need|it|so)\b|"
    r"यही|यह|ये|बस|सब|कृपया|मुझे|हमें|चाहिए|चाहिये|है",
    re.IGNORECASE,
)


def requests_in(relief: str) -> List[str]:
    """The separate things the client asks the court for, in their own words."""
    parts = [part.strip() for part in _ONE_RELIEF_RE.split(normalize(relief))]
    return [part for part in parts if re.search(r"[^\W_]", _NO_REQUEST_RE.sub("", part))]


# The template ends every prayer with this one itself.
_GENERAL_RELIEF_RE = re.compile(r"\b(?:any|such) (?:other|further)\b.*\b(?:relief|orders?)\b|अन्य[^।]*(?:राहत|अनुतोष|आदेश)", re.IGNORECASE)
# What is asked for -> how that looks in the prayer.
_MUST_ASK = {
    "to punish the other side": (r"\bpunish|\bsa[zj]a+\b|\bjail\b|सज़ा|सजा|दंड|दण्ड", r"\bpunish|\bsentence|\bconvict|सज़ा|सजा|दंड|दण्ड"),
    "for interest": (r"\binterest\b(?!\s+of\s+justice)|\bby[ae]a?j\b|ब्याज|सूद", r"\binterest\b(?!\s+of\s+justice)|ब्याज|सूद"),
    "to have something removed": (r"\bremove|\bdelete|\bhat(?:wa|a)\w*|हटा|हटवा", r"\bremov|\bdelet|\btak(?:e|ing) down|\bvaca|\bpossession|हटा|हटवा|कब्ज"),
}
_KEEP_IT_RE = re.compile(r"\brestrain\w*\b[^.\n]{0,80}\bfrom (?:deleting|removing|taking down)", re.IGNORECASE)
_GIVE_HI = r"(?:भुगतान|वापस|लौटा|दिला|अदा|दिए|दी जाए|सौंप)"


def prayer_items(text: str, relief: str) -> List[str]:
    """The reliefs the client asked for, without the general one that the template adds."""
    return [line for line in to_paragraphs(text) if not _GENERAL_RELIEF_RE.search(line) or _GENERAL_RELIEF_RE.search(relief)]


def _prayer_problems(lines: List[str], relief: str, p_label: str, r_label: str, language: DraftLanguage) -> List[str]:
    problems = []
    text, relief = normalize("\n".join(lines)), normalize(relief)
    if len(lines) > max(len(requests_in(relief)), 1):
        problems.append("it asks the court for more than the client asked for")
    for what, (said, written) in _MUST_ASK.items():
        if re.search(normalize(said), relief, re.IGNORECASE) and not re.search(normalize(written), text, re.IGNORECASE):
            problems.append(f"it leaves out that the client asked {what}")
    if _KEEP_IT_RE.search(text):
        problems.append("it asks the court for the opposite of what the client wants")
    # "वादी का सामान प्रतिवादी को लौटाया जाए": here the client would be the one who pays.
    p, r = re.escape(p_label), re.escape(r_label)
    # "प्रतिवादी को ... लौटाया जाए" says the same, "प्रतिवादी को ... लौटाने का आदेश दिया जाए" is right.
    given_to_other_side = (
        rf"{p}(?:(?!{r}).)*(?<![\u0900-\u097F]){r} को(?:(?!{p}).){{0,40}}{_GIVE_HI}"
        rf"|(?<![\u0900-\u097F]){r} को(?:(?!आदेश|निर्देश|दंड|दण्ड|सज)[^\n।])*(?:लौटा|दिला|सौंप|दि|अदा कि|भुगतान कि)(?:या|यी|ई|ए|ा|ी|े) जा"
    )
    # "Direct the Accused to recover Rs 2,00,000 from the Complainant": the victim would pay a second time.
    taken_from_client = (
        rf"\b{r} to (?:recover|collect|receive|take|get)\b[^;\n]{{0,120}}\bfrom (?:the )?{p}\b"
        rf"|\bdirect(?:ing)? (?:the )?{p} to (?:pay|repay|refund|return|compensate)\b"
    )
    if language == "en" and re.search(taken_from_client, text, re.IGNORECASE):
        problems.append(f"it makes {p_label} pay, while {p_label} is the one who asks")
    if language == "hi" and re.search(given_to_other_side, text):
        problems.append(
            f"it makes the court give something to {r_label}, while {p_label} is the one who asks "
            f'(write "{r_label} को ... लौटाने का आदेश दिया जाए" or "{p_label} को ... दिलाया जाए")'
        )
    return problems


def wording_problems(section: str, text: str, case_type: str, language: DraftLanguage, relief: str = "") -> List[str]:
    """What makes a text unfit for a pleading although every fact in it is right."""
    words = labels(case_type, language)
    lines = to_paragraphs(text) if section != "prayer" else prayer_items(text, relief)
    if not lines:
        return ["it is empty"]
    problems = []
    plain = _QUOTED_RE.sub("", "\n".join(lines))
    if FIRST_PERSON[language].search(plain):
        problems.append("it speaks as the client instead of about the client")
    if language == "en" and _HINGLISH_LEFTOVER_RE.search(plain):
        problems.append("it still contains Hindi words")
    if len({" ".join(line.lower().split()).strip(" .;,") for line in lines}) < len(lines):
        problems.append("it repeats itself")
    blank = _OWN_BLANK_RE.search(plain)
    if blank:
        problems.append(f"it has the blank {blank[0]}: write only what the client said and leave the rest out")
    if section != "prayer" and re.search(rf"\b{re.escape(words['p_label'])}\b(?:,[^,\n]*,)?\s+(?:has\s+|had\s+)?demanded\b[^.\n]*\bdowry", plain):
        problems.append(f"it says that {words['p_label']} demanded dowry, while {words['p_label']} complains about that demand")
    if section == "prayer":
        lines = [use_labels(line, case_type, language) for line in lines]
        problems += _prayer_problems(lines, relief, words["p_label"], words["r_label"], language)
    else:
        if not any(words[key] in use_labels(plain, case_type, language) for key in ("p_label", "r_label")):
            problems.append(
                f"it does not call the client {words['p_label']} and the other side {words['r_label']} "
                f"(put {words['r_label']} before the name of the other side)"
            )
    return problems


def to_paragraphs(text: str) -> List[str]:
    """Model output -> clean paragraphs: no numbering, no markdown, no headings."""
    paragraphs = []
    for line in text.replace("**", "").replace("__", "").splitlines():
        line = _LIST_PREFIX_RE.sub("", line.strip().lstrip("#").strip())
        line = _GRANT_TO_DO_RE.sub("direct ", _PLEASED_RE.sub("", _STRAY_THE_RE.sub("", line)))
        if len(line) > 12 and not line.endswith(":"):
            paragraphs.append(line)
    return paragraphs


@dataclass
class DraftResult:
    sections: Dict[str, str]
    sources: Dict[str, str]
    model_used: str
    generation_time: float
    review_notes: Dict[str, Any] = field(default_factory=dict)
    to_confirm: List[str] = field(default_factory=list)

    @property
    def full_text(self) -> str:
        return "\n\n".join(self.sections[s] for s in SECTION_ORDER)


@dataclass
class SectionResult:
    text: str
    source: str
    # False when the user's instruction could not be applied (no AI engine was available).
    instruction_applied: bool = True


class LegalDraftGenerator:
    """Fills the fixed format; the engine chain (cloud -> local) words the AI sections."""

    def __init__(self, engine: Optional[WritingEngine] = None) -> None:
        self.engine = engine or get_engine()
        self.template = TemplateGenerator()

    # ── Context ──────────────────────────────────────────────────────────────
    @staticmethod
    def _prepare(context: Dict) -> Dict:
        """The pipeline's context with a known case type and language, plus everything the user said."""
        case_type = context.get("case_type")
        ctx = {
            **context,
            "case_type": case_type if case_type in CASE_TYPE_CONFIG else DEFAULT_CASE_TYPE,
            "language": "hi" if context.get("language") == "hi" else "en",
        }
        said = [ctx.get(key) for key in ("description", "relief_sought", "petitioner_name", "respondent_name", "court", "location", "incident_date", "amount")]
        ctx["user_text"] = "\n".join([str(value) for value in said if value] + list(ctx.get("statutes") or []))
        ctx["respelled"] = []
        for date in dates_in(ctx.get("incident_date") or "")[:1]:
            ctx["incident_date"] = format_date(date, ctx["language"])
        if ctx["language"] == "hi":
            for amount in amounts_in(ctx.get("amount") or "")[:1]:
                ctx["amount"] = format_inr(amount, "hi")
        if ctx["language"] == "en":
            for key in ("petitioner_name", "respondent_name", "court", "location"):
                name = romanize_name(ctx.get(key) or "")
                if name != (ctx.get(key) or ""):
                    ctx["respelled"].append(name)
                    ctx[key] = name
            ctx["user_text"] = "\n".join([ctx["user_text"], *ctx["respelled"]])
        return ctx

    @staticmethod
    def _check(ctx: Dict, must_keep: str = "", extra_source: str = "") -> Check:
        """What a model's text must satisfy: right language, nothing invented, nothing important lost."""
        source = f"{ctx['user_text']}\n{extra_source}"
        needed_amounts, needed_dates = amounts_in(must_keep), dates_in(must_keep)

        def check(text: str) -> List[str]:
            problems = [f"it adds {thing}, which the client never mentioned" for thing in find_unsupported(text, source)]
            devanagari, latin = len(_DEVANAGARI_RE.findall(text)), len(_LATIN_RE.findall(text))
            if (ctx["language"] == "hi") != (devanagari > latin):
                problems.append(f"it is not written in {draft_language_name(ctx['language'])}")
            elif ctx["language"] == "en" and detect_language(text) != "en":
                problems.append("it still contains Hindi words")
            written_amounts, written_dates = amounts_in(text), dates_in(text)
            problems += [f"it leaves out the amount {format_inr(a)}" for a in needed_amounts if a not in written_amounts]
            for date in needed_dates:
                if not any(date[:2] == other[:2] for other in written_dates):
                    problems.append("it leaves out the date " + "/".join(str(part) for part in reversed(date) if part))
            return problems

        return check

    # ── Sections ─────────────────────────────────────────────────────────────
    async def _ai_paragraphs(self, section: str, ctx: Dict) -> Optional[Written]:
        """AI wording for the facts or the prayer, or None when the template has to do it."""
        choice: EngineChoice = ctx.get("engine") or EngineChoice()
        facts, _ = split_particulars(ctx.get("description") or "")
        language = ctx["language"]
        relief = ctx.get("relief_sought") or ""
        if section == "complaint_body" and facts:
            tuned_messages = facts_messages(
                facts, ctx["case_type"], language, ctx.get("petitioner_name") or "", ctx.get("respondent_name") or ""
            )
            check = self._check(ctx, must_keep=facts)
        elif section == "prayer" and relief:
            tuned_messages = prayer_messages(relief, facts, ctx["case_type"], language)
            check = self._check(ctx, must_keep=relief)
        else:
            return None

        def usable(text: str) -> List[str]:
            problems = check(text) + wording_problems(section, text, ctx["case_type"], language, relief)
            client, other = _roles(ctx)
            words = labels(ctx["case_type"], language)
            if client and other and roles_swapped(text, words["p_label"], words["r_label"], client, other):
                problems.append(f"it mixes up the sides: {words['p_label']} is the {client}, {words['r_label']} is the {other}")
            return problems

        return await self.engine.write(
            cloud_messages(section, ctx, without_introduction(facts)),
            max_tokens=settings.LLM_MAX_TOKENS,
            choice=choice,
            check=usable,
            tuned_messages=tuned_messages,
            simple_english=language == "en" and detect_language(facts) == detect_language(relief) == "en",
        )

    async def _section(self, section: str, ctx: Dict) -> SectionResult:
        written = await self._ai_paragraphs(section, ctx) if section in AI_SECTIONS else None
        if written:
            lines = prayer_items(written.text, ctx["relief_sought"]) if section == "prayer" else to_paragraphs(written.text)
            paragraphs = [use_labels(line, ctx["case_type"], ctx["language"]) for line in lines]
            if ctx["language"] == "hi":
                # One way of writing dates and numbers in the whole draft, the template's: 5 मई 2018.
                paragraphs = [with_hindi_months(normalize(line)) for line in paragraphs]
            return SectionResult(self.template.generate_section(section, ctx, paragraphs), written.source)
        return SectionResult(self.template.generate_section(section, ctx), "template")

    async def generate_draft(self, context: Dict) -> DraftResult:
        """All 7 sections, with a record of who wrote what and what is still missing."""
        ctx = self._prepare(context)
        choice: EngineChoice = ctx.get("engine") or EngineChoice()
        started = time.monotonic()
        results = {section: await self._section(section, ctx) for section in SECTION_ORDER}
        sections = {name: result.text for name, result in results.items()}
        sources = {name: result.source for name, result in results.items()}

        facts, _ = split_particulars(ctx.get("description") or "")
        facts_source = sources["complaint_body"]
        facts_by_cloud = not facts_source.startswith(("local:", "template"))
        notes: Dict[str, Any] = {
            "written_by": facts_source,
            # Why the facts were not written by a cloud model; "" when they were.
            "fallback_reason": "" if facts_by_cloud else self.engine.why_not_cloud(choice),
            "facts_in_own_words": facts_source == "template" and in_own_words(facts, ctx["language"]),
            # Names the user wrote in Hindi script, spelled by us in the English draft.
            "check_spelling": ctx["respelled"],
            # [petitioner, respondent] when we worked out the sides ourselves: a swap would ruin the pleading.
            "check_sides": [ctx.get("petitioner_name") or "", ctx.get("respondent_name") or ""] if ctx.get("parties_guessed") else [],
        }
        return DraftResult(
            sections=sections,
            sources=sources,
            # The fixed sections are always the template's; what matters is who worded the AI ones.
            model_used="+".join(dict.fromkeys(sources[section] for section in AI_SECTIONS)),
            generation_time=round(time.monotonic() - started, 2),
            review_notes=notes,
            to_confirm=list(dict.fromkeys(_MARKER_RE.findall("\n".join(sections.values())))),
        )

    async def regenerate_section(
        self, section: str, context: Dict, current_text: str = "", instruction: str = ""
    ) -> SectionResult:
        """Write one section again; with an instruction, edit the text the user is looking at."""
        ctx = self._prepare(context)
        if not instruction:
            return await self._section(section, ctx)
        current = current_text or self.template.generate_section(section, ctx)
        facts, _ = split_particulars(ctx.get("description") or "")
        messages = [
            {"role": "system", "content": EDIT_SYSTEM.format(language=draft_language_name(ctx["language"]))},
            {"role": "user", "content": f"Section:\n{current}\n\nFacts: {facts}\n\nInstruction: {instruction}"},
        ]
        written = await self.engine.write(
            messages,
            max_tokens=settings.LLM_MAX_TOKENS,
            choice=ctx.get("engine") or EngineChoice(),
            check=self._check(ctx, extra_source=f"{current}\n{instruction}"),
        )
        if written:
            return SectionResult(written.text.replace("**", ""), written.source)
        # Never throw away what the user has: without an engine the section stays as it was.
        return SectionResult(current, "template", instruction_applied=False)
