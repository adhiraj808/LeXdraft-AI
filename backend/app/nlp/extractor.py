"""Prompt -> structured FactSheet via LLM (or deterministic fallback).

The LLM is asked to extract ONLY the fields listed in EXTRACT_PROMPT.
No narration, no date normalisation, no completion. Missing fields
become MISSING in the FactSheet.

Grounding check: every extracted value must be traceable to the raw
prompt; otherwise it is downgraded to MISSING.
"""

import json
import logging
import re
from typing import Dict, Optional

from app.nlp.fact_sheet import (
    FactSheet,
    grounded_party,
    is_grounded,
    build_from_text,
    FactField,
    PartyFact,
    normalize_amount_inr,
)
from app.nlp.generator.cloud import CloudGenerator
from app.nlp.language import FIRST_PERSON, dates_in, detect_language, event_dates, format_date, named_parties, unwrap, wanted
from app.nlp.parties import is_party, sides

logger = logging.getLogger(__name__)

EXTRACT_PROMPT = """You extract structured legal case facts from the user's text.
Return ONLY a valid JSON object with these exact keys — no narration, no explanation,
no markdown fences. If a field is not explicitly stated in the text, use null.

Keys:
- petitioner_name: the complainant/plaintiff/petitioner name, copied exactly as written (or null)
- respondent_name: the accused/respondent/defendant name (or null)
- contract_date: the contract/execution date as written (or null)
- delivery_date: the promised delivery/performance date as written (or null)
- notice_dates: array of legal notice dates as written (or [])
- notice_mode: the mode of notice delivery (e.g., "registered post", "email", "courier", "hand delivery") as written (or null)
- incident_date: the key incident/breach date as written (or null)
- contract_value: the contract amount/consideration as written (or null)
- damages_claimed: the damages amount claimed as written (or null)
- place: the place/jurisdiction/city as written (or null)
- claim_type_raw: the exact phrase describing the claim from the user's text (or null)
- claim_type_enum: one of "NON_DELIVERY_OF_GOODS", "BREACH_OF_CONTRACT", "CHEQUE_BOUNCE", "SPECIFIC_PERFORMANCE", "RECOVERY_OF_DUES", "DAMAGES", "EVICTION", "DIVORCE", "TERMINATION", "WRONGFUL_TERMINATION", "OTHER" (or null)
- statutes_cited_by_user: array of statute references the user explicitly mentions (or [])
- relief_sought: array of relief items the client wants, verbatim (or [])
- has_arbitration_clause: "yes" | "no" | "unknown" (or null)

The text may be in English, Hindi or Hinglish (Hindi in Roman letters). Copy values exactly as they are written
in the text; do not translate or transliterate them.

User text:
"""

def _parse_json_object(text: str) -> Optional[Dict]:
    text = text.strip()
    # Strip markdown fences if present
    if text.startswith("```"):
        text = text[3:]
        if text.startswith("json"):
            text = text[4:]
        text = text.rstrip("`").strip()
    try:
        parsed = json.loads(text)
    except Exception:
        # Try to find a JSON object inside
        import re

        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group(0))
            except Exception:
                return None
        else:
            return None
    return parsed if isinstance(parsed, dict) else None


async def _llm_extract(prompt: str, cloud: CloudGenerator) -> Optional[Dict]:
    """Ask the first working cloud provider for the fields. None when none answers with JSON."""
    messages = [
        {"role": "system", "content": "You extract structured legal case data. Output only JSON."},
        {"role": "user", "content": EXTRACT_PROMPT + prompt},
    ]
    for provider in cloud.providers():
        text = await cloud.call(provider, messages, max_tokens=2000)
        data = _parse_json_object(text) if text else None
        if data:
            return data
    return None


def _build_fact_sheet(raw_prompt: str, llm_data: Optional[Dict], entities: Optional[Dict] = None) -> FactSheet:
    """Build a grounded FactSheet from LLM output + raw prompt + NER entities."""
    # Start from deterministic fallback (all INFERRED)
    sheet = build_from_text(raw_prompt, entities)

    if not llm_data:
        return sheet

    # Override with LLM-provided values IF they are grounded in the prompt
    # Petitioner / Respondent (names grounded, role/user_side INFERRED)
    pet = llm_data.get("petitioner_name")
    if pet and is_grounded(pet, raw_prompt):
        # Infer role from prompt context
        role = "plaintiff"  # LLM says petitioner = plaintiff side
        p = grounded_party(pet, raw_prompt, role=role)
        if p:
            sheet.parties = [p] + [x for x in sheet.parties if x.name != p.name]

    resp = llm_data.get("respondent_name")
    if resp and is_grounded(resp, raw_prompt):
        role = "defendant"  # LLM says respondent = defendant side
        r = grounded_party(resp, raw_prompt, role=role)
        if r:
            if not any(x.name == r.name for x in sheet.parties):
                sheet.parties.append(r)

    # Scalar fields — grounded override
    scalar_map = {
        "contract_date": "contract_date",
        "delivery_date": "delivery_date",
        "incident_date": "incident_date",
        "contract_value": "contract_value",
        "damages_claimed": "damages_claimed",
        "place": "place",
        "has_arbitration_clause": "has_arbitration_clause",
    }
    for llm_key, sheet_attr in scalar_map.items():
        val = llm_data.get(llm_key)
        if val and is_grounded(val, raw_prompt):
            # Normalize amount_inr for money fields
            normalized = None
            if sheet_attr in ("contract_value", "damages_claimed"):
                amt = normalize_amount_inr(val)
                normalized = {"amount_inr": amt} if amt else None
            setattr(
                sheet,
                sheet_attr,
                FactField(value=val, status="PROVIDED", source_span=val, normalized=normalized),
            )

    # notice_mode: grounded override
    notice_mode_val = llm_data.get("notice_mode")
    if notice_mode_val and is_grounded(notice_mode_val, raw_prompt):
        sheet.notice_mode = FactField(value=notice_mode_val, status="PROVIDED", source_span=notice_mode_val)

    # claim_type: enum (INFERRED) + raw phrase (PROVIDED)
    claim_enum = llm_data.get("claim_type_enum")
    claim_raw = llm_data.get("claim_type_raw")
    if claim_raw and is_grounded(claim_raw, raw_prompt):
        sheet.claim_type_raw = FactField(value=claim_raw, status="PROVIDED", source_span=claim_raw)
        if claim_enum and claim_enum in [
            "NON_DELIVERY_OF_GOODS", "BREACH_OF_CONTRACT", "CHEQUE_BOUNCE",
            "SPECIFIC_PERFORMANCE", "RECOVERY_OF_DUES", "DAMAGES", "EVICTION",
            "DIVORCE", "TERMINATION", "WRONGFUL_TERMINATION", "OTHER"
        ]:
            sheet.claim_type = FactField(value=claim_enum, status="INFERRED", source_span=claim_raw)

    # relief_sought: list of items
    relief_arr = llm_data.get("relief_sought") or []
    if relief_arr:
        grounded_relief = []
        for item in relief_arr:
            if item and is_grounded(item, raw_prompt):
                grounded_relief.append(FactField(value=item, status="PROVIDED", source_span=item))
        if grounded_relief:
            sheet.relief_sought = grounded_relief

    # Array fields
    notice_dates = llm_data.get("notice_dates") or []
    if notice_dates:
        grounded_notices = [
            FactField(value=d, status="PROVIDED", source_span=d)
            for d in notice_dates
            if d and is_grounded(d, raw_prompt)
        ]
        if grounded_notices:
            sheet.notice_dates = grounded_notices

    statutes = llm_data.get("statutes_cited_by_user") or []
    if statutes:
        grounded_statutes = [
            s for s in statutes if s and is_grounded(s, raw_prompt)
        ]
        if grounded_statutes:
            sheet.statutes_cited_by_user = list(
                dict.fromkeys(sheet.statutes_cited_by_user + grounded_statutes)
            )

    return sheet


def _set_parties(sheet: FactSheet, llm_data: Optional[Dict]) -> None:
    """What the user says outright beats the AI's reading, which beats what the events tell."""
    prompt = sheet.raw_prompt
    petitioner, respondent = named_parties(prompt)
    read = [
        name if isinstance(name, str) and name and is_grounded(name, prompt) else None
        for name in ((llm_data or {}).get("petitioner_name"), (llm_data or {}).get("respondent_name"))
    ]
    if not any(read):
        read = list(sides(prompt))
        narrator = petitioner or (FIRST_PERSON["en"].search(prompt) and not re.search(r"\bclients?\b", prompt, re.IGNORECASE))
        if narrator and not read[1] and detect_language(prompt) == "en":
            # "Rahul hit my car": whoever says "my" is the one who complains, so a single other name is the other side.
            others = [p for p in sheet.parties if p.status != "MISSING" and is_party(p.name) and not _same_name(p.name, petitioner)]
            read[1] = others[0].name if len(others) == 1 else next((p.name for p in others if p.role == "defendant"), None)
    if _same_name(read[1], petitioner) or _same_name(read[0], respondent):
        read.reverse()  # the AI had the sides the wrong way round

    def party(stated: Optional[str], guess: Optional[str], role: str, blank: str) -> PartyFact:
        status = "PROVIDED" if stated else "INFERRED" if guess else "MISSING"
        return PartyFact(name=stated or guess or blank, role=role, status=status)

    sheet.parties = [
        party(petitioner, read[0], "plaintiff", "[Party 1]"),
        party(respondent, read[1], "defendant", "[Party 2]"),
    ]


def _same_name(a: Optional[str], b: Optional[str]) -> bool:
    """'Main Ramesh Kumar' (I, Ramesh Kumar) and 'Ramesh Kumar' are one person."""
    return bool(a and b) and (a.lower() in b.lower() or b.lower() in a.lower())


def _set_relief(sheet: FactSheet) -> None:
    """What the user asks for in as many words ("I want my job back", "Mujhe paise wapas chahiye")."""
    relief = wanted(sheet.raw_prompt)
    if relief and not sheet.relief_sought:
        sheet.relief_sought = [FactField(value=relief, status="PROVIDED", source_span=relief)]


def _set_incident_date(sheet: FactSheet, from_ai: bool) -> None:
    """Keep a date only if it can be the day of the dispute; with several to choose from, leave it open."""
    possible = event_dates(sheet.raw_prompt)
    given = dates_in(sheet.incident_date.value or "")
    if given and given[0] in possible and (from_ai or len(possible) == 1):
        return
    if len(possible) == 1:
        sheet.incident_date = FactField(value=format_date(possible[0]), status="INFERRED")
    elif given or not sheet.incident_date.provided():
        sheet.incident_date = FactField()


async def extract_case_fields(prompt: str, cloud: Optional[CloudGenerator] = None) -> FactSheet:
    """FactSheet of a free prompt. Without `cloud` (offline, or the user chose local) it uses patterns only."""
    prompt = unwrap(prompt)
    llm_data = await _llm_extract(prompt, cloud) if cloud else None
    sheet = _build_fact_sheet(prompt, llm_data)
    _set_parties(sheet, llm_data)
    _set_relief(sheet)
    _set_incident_date(sheet, from_ai=bool(llm_data and llm_data.get("incident_date")))
    return sheet
