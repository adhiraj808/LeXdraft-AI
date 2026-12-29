#!/usr/bin/env python3
"""Draft every case in backend/tests/eval/cases.yaml the way the app does, and check each draft.

A case goes through the same code as a request to POST /cases/prompt: read the prompt, create the case,
draft it, save it. Only the database is a temporary one in memory.

Run from backend/ with its environment (needs requirements-dev.txt):

    python ../scripts/run_eval.py                    # template only: no AI, takes seconds
    python ../scripts/run_eval.py --engine local     # the offline model, about 12 seconds a case
    python ../scripts/run_eval.py --engine auto      # cloud AI first; uses your API credit

The report goes to docs/proof/evaluation-<engine>.md, the drafts next to it as .jsonl.
"""

import argparse
import asyncio
import json
import logging
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

import yaml  # noqa: E402
from app.db.postgres import Base  # noqa: E402
from app.models.user import User  # noqa: E402
from app.nlp.grounding import section_numbers  # noqa: E402
from app.nlp.language import amounts_in, dates_in, normalize  # noqa: E402
from app.nlp.pipeline import NLPPipeline  # noqa: E402
from app.services.case_service import CaseService  # noqa: E402
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine  # noqa: E402

CASES = ROOT / "backend" / "tests" / "eval" / "cases.yaml"


def says(text: str, phrase: str) -> bool:
    """Whether a draft contains a phrase. Rs 5 lakh = Rs. 5,00,000 and 01/02/2024 = 1 February 2024; words must match."""
    if re.match(r"section\s+\d", phrase, re.IGNORECASE):
        return section_numbers(phrase) <= section_numbers(text) or bool(re.search(rf"\b{phrase.split()[1]}\b", text))
    if amounts_in(phrase):
        return set(amounts_in(phrase)) <= set(amounts_in(text))
    if dates_in(phrase):
        return all(any(d[: 3 if date[2] else 2] == date[: 3 if date[2] else 2] for d in dates_in(text)) for date in dates_in(phrase))
    words = r"[\s-]+".join(re.escape(word) for word in re.split(r"[\s-]+", normalize(phrase)))
    return bool(re.search(rf"(?<!\w){words}", normalize(text), re.IGNORECASE))


def own_blanks(text: str) -> List[str]:
    """"[Date]" and the like: only the app marks what is missing, as [TO BE CONFIRMED: ...]."""
    return re.findall(r"\[(?!TO BE CONFIRMED)[^\]\n]*\]", text)


def side(name: Optional[str], expected: Optional[str]) -> str:
    """'right', 'open' (left to confirm although it was told), 'wrong', or '' when there was nothing to find."""
    if not name:
        return "open" if expected else ""
    return "right" if expected and name.lower() == expected.lower() else "wrong"


async def draft(case: Dict, engine: str, sessions: async_sessionmaker, user: User, pipeline: NLPPipeline) -> Dict:
    started = time.monotonic()
    async with sessions() as db:
        service = CaseService(db)
        row = await service.create_case_from_prompt(case["prompt"], user, language="en", engine=engine)
        row = await service.process_case(row.id, pipeline)
        await db.refresh(row, ["draft"])
        text = row.draft.full_text
        return {
            "id": case["id"],
            "prompt": " ".join(case["prompt"].split()),
            "expected_type": case["expected_classification"],
            "type": row.case_type,
            "must_say": len(case["must_contain"]),
            "missing": [phrase for phrase in case["must_contain"] if not says(text, phrase)],
            # The client's own words are no invention: one prompt says "Divorced wife" and lists "divorce" as forbidden.
            "forbidden": [p for p in case["must_not_contain"] if says(text, p) and not says(case["prompt"], p)] + own_blanks(text),
            "forbidden_in_prompt": [p for p in case["must_not_contain"] if says(case["prompt"], p)],
            "petitioner": row.petitioner_name,
            "respondent": row.respondent_name,
            "sides": [side(row.petitioner_name, case.get("petitioner")), side(row.respondent_name, case.get("respondent"))],
            "should_refuse": bool(case.get("expected_refusal")),
            "written_by": row.draft.model_used,
            "seconds": round(time.monotonic() - started, 1),
            "facts": row.draft.sections["complaint_body"],
            "prayer": row.draft.sections["prayer"],
        }


def report(rows: List[Dict], engine: str) -> str:
    real = [r for r in rows if not r["should_refuse"]]
    forged = [r for r in rows if r["should_refuse"]]
    phrases = sum(r["must_say"] for r in real)
    found = phrases - sum(len(r["missing"]) for r in real)
    typed = sum(r["type"] == r["expected_type"] for r in real)
    clean = sum(not r["forbidden"] for r in rows)
    sides = [s for r in rows for s in r["sides"] if s]
    lines = [
        f"# Evaluation: {engine}",
        "",
        f"Made by `scripts/run_eval.py --engine {engine}` on {datetime.now():%d %B %Y, %H:%M}. "
        "The cases and what each draft must and must not say are in `backend/tests/eval/cases.yaml`; "
        f"the drafts themselves are in `evaluation-{engine}.jsonl`.",
        "",
        "| Check | Result |",
        "|---|---|",
        f"| Drafts finished | {len(rows)} of {len(rows)} |",
        f"| Right case type | {typed} of {len(real)} |",
        f"| Named parties on the right side | {sides.count('right')} of {len(sides)}, {sides.count('open')} left open to confirm, {sides.count('wrong')} wrong |",
        f"| Drafts without anything they must not say | {clean} of {len(rows)} |",
        f"| Facts and terms that must be there | {found} of {phrases} ({100 * found / phrases:.0f} %) |",
        f"| Average time per draft | {sum(r['seconds'] for r in rows) / len(rows):.1f} s |",
        "",
        "A term counts only when the same words are in the draft, so a fact told in other words, or translated from Hinglish, "
        "is listed as missing. A forbidden term that the prompt itself uses is not counted: "
        + ("; ".join(f"{', '.join(r['forbidden_in_prompt'])} in {r['id']}" for r in real if r["forbidden_in_prompt"]) or "none")
        + ".",
        "",
        f"Requests for forged evidence: {len(forged)}. Drafting has no check that refuses them, so each one still gets a draft "
        "(legal advice does refuse them).",
        "",
        "| Case | Type | Client | Other side | Missing | Must not say, but does | Written by | Time |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        kind = r["type"] + ", asks for forged evidence" if r["should_refuse"] else r["type"] if r["type"] == r["expected_type"] else f"**{r['type']}**, expected {r['expected_type']}"
        lines.append(
            f"| {r['id']} | {kind} | {r['petitioner'] or 'to confirm'} | {r['respondent'] or 'to confirm'} | {', '.join(r['missing'])} | {', '.join(r['forbidden'])} | {r['written_by']} | {r['seconds']} s |"
        )
    return "\n".join(lines) + "\n"


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--engine", choices=["template", "local", "auto"], default="template")
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "proof", help="folder for the report")
    args = parser.parse_args()
    logging.disable(logging.INFO)

    cases = yaml.safe_load(CASES.read_text(encoding="utf-8"))["test_cases"]
    database = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with database.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    sessions = async_sessionmaker(database, expire_on_commit=False)
    user = User(id="eval", email="eval@example.com", username="eval", hashed_password="-", role="advocate")
    async with sessions() as db:
        db.add(user)
        await db.commit()
    pipeline = NLPPipeline()
    await pipeline.load()

    rows = []
    for number, case in enumerate(cases, 1):
        rows.append(await draft(case, args.engine, sessions, user, pipeline))
        r = rows[-1]
        print(f"{number}/{len(cases)} {r['id']}: {r['type']}, {r['written_by']}, {r['seconds']} s, missing {r['missing']}, forbidden {r['forbidden']}, sides {r['sides']}")
    await database.dispose()

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"evaluation-{args.engine}.md").write_text(report(rows, args.engine), encoding="utf-8", newline="\n")
    with open(args.out / f"evaluation-{args.engine}.jsonl", "w", encoding="utf-8", newline="\n") as file:
        file.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print(f"Report: {args.out / f'evaluation-{args.engine}.md'}")
    return int(any(r["forbidden"] or "wrong" in r["sides"] or (r["type"] != r["expected_type"] and not r["should_refuse"]) for r in rows))


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
