"""Checks AI-written text against what the user actually said.

If the user never mentioned a bank, a legal notice or a date, neither may the draft. The check is
deliberately simple and explainable: amounts, dates, percentages, section numbers, case citations,
titled names and a list of concrete things (bank, FIR, vehicle, ...) must all occur in the user's
own text. It works across languages because both sides are read together with their English legal
terms (see ``app.nlp.language``).
"""

import re
from typing import Dict, List, Set, Tuple

from app.nlp.language import amounts_in, arrears_in, dates_in, detect_language, format_inr, with_gloss

# name -> (what mentions it, what makes it obvious without being said)
_CONCEPTS: Dict[str, Tuple[str, str]] = {
    "a bank": (r"\bbank(?:s|er|ers|ing)?\b", r"\bcheque|\bupi\b|\bneft\b|\brtgs\b|\baccount\b|\batm\b|\bcyber\b"),
    "a cheque": (r"\bcheques?\b", r"\bsection 138\b|\bdishono"),
    "an FIR": (r"\bf\.?i\.?r\b\.?|first information report", ""),
    "the police": (r"\bpolice\b|investigating officer", r"\bf\.?i\.?r\b|\barrest|\bcyber\b"),
    "a hospital or medical record": (r"\bhospitals?\b|\bmedical\b|\bdoctors?\b|\bmlc\b|post-?mortem", r"\baccident\b|\binjur"),
    "a vehicle": (r"\bvehicles?\b|\bcar\b|\btruck\b|\bmotor ?cycle\b|\bbike\b|\bscooter\b", r"\baccident\b|\bmotor\b"),
    "dowry": (r"\bdowry\b", ""),
    "a marriage": (r"\bmarriage\b|\bmarried\b|\bwedding\b|\bmatrimonial\b", r"\bhusband\b|\bwife\b|\bdivorce\b|\bdowry\b"),
    "children": (r"\bchild(?:ren)?\b|\bcustody\b", r"\bson\b|\bdaughter\b|\bminor\b|\bbaby\b"),
    "a loan": (r"\bloans?\b|\blent\b|\bborrow\w*", r"\bcredit\b|\brepay|\breturn"),
    "invoices or receipts": (r"\binvoices?\b|\breceipts?\b|\bbills?\b", ""),
    "a legal notice": (r"\b(?:legal|demand|statutory|written) notices?\b", r"\bnotices?\b"),
    "a written agreement": (r"\bwritten (?:agreement|contract)\b|\bmemorandum of understanding\b|\bsale deed\b", r"\bagreement\b|\bcontract\b|\bdeed\b|\bmou\b"),
    "emails or messages": (r"\be-?mails?\b|\bwhats ?app\b|\bsms\b", r"\bmessages?\b|\bchats?\b"),
    "a witness": (r"\b(?:eye-?)?witness(?:es)?\b", r"\bsaw\b|\bseen by\b|\bin front of\b"),
    "a theft": (r"\btheft\b|\bstole\w*", r"\brobb"),
}  # fmt: skip
_COMPILED = {
    name: (re.compile(said, re.IGNORECASE), re.compile(f"{said}|{implied}" if implied else said, re.IGNORECASE))
    for name, (said, implied) in _CONCEPTS.items()
}

CITATION_RE = re.compile(
    r"\b[A-Z][\w.&']+(?:\s+[A-Z][\w.&']+)*\s+(?:v\.|vs\.?|versus)\s+[A-Z][\w&']+|\bAIR\s+\d{4}\b|\(\d{4}\)\s*\d+\s*SCC\b|\b\d{4}\s+SCC\b"
)
_SECTION_RE = re.compile(r"(?:\b(?:sections?|sec\.|articles?|u/s)|धारा|अनुच्छेद)\s*((?:\d+[A-Z]{0,2}(?:\(\w+\))*(?:\s*(?:,|/|and|&|या|व)\s*)?)+)", re.IGNORECASE)
_NUMBER_RE = re.compile(r"\d+[A-Z]{0,2}", re.IGNORECASE)
_PERCENT_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:%|per\s?cent\b|प्रतिशत)", re.IGNORECASE)
_TITLED_NAME_RE = re.compile(r"\b(?:Mr|Mrs|Ms|Shri|Smt|Sh|Dr|Adv)\.?\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)")


def mentions(text: str) -> Set[str]:
    """Which of the concrete things above the text mentions."""
    glossed = with_gloss(text)
    return {name for name, (said, _) in _COMPILED.items() if said.search(glossed)}


def section_numbers(text: str) -> Set[str]:
    """{'138', '420'} for 'Sections 138 and 420'. Sub-sections are ignored: 318(4) counts as 318."""
    found: Set[str] = set()
    for group in _SECTION_RE.findall(text or ""):
        found.update(number.upper() for number in _NUMBER_RE.findall(re.sub(r"\(\w+\)", "", group)))
    return found


def _date_known(date: Tuple[int, int, int], known: List[Tuple[int, int, int]]) -> bool:
    year, month, day = date
    return any(year == y and month == m and day in (0, d) for y, m, d in known)


def find_unsupported(text: str, source: str) -> List[str]:
    """Things stated in `text` that `source` (everything the user gave us) does not contain.

    Returns short English descriptions, usable both as feedback to the model and in the review notes.
    """
    problems: List[str] = []

    known_amounts = {*amounts_in(source), *arrears_in(source)}
    problems += [f"the amount {format_inr(a)}" for a in amounts_in(text) if a not in known_amounts]

    known_dates = dates_in(source)
    for date in dates_in(text):
        if not _date_known(date, known_dates):
            problems.append("the date " + "/".join(str(part) for part in reversed(date) if part))

    known_percent = set(_PERCENT_RE.findall(source))
    problems += [f"the rate {p}%" for p in dict.fromkeys(_PERCENT_RE.findall(text)) if p not in known_percent]

    known_sections = section_numbers(source) | set(re.findall(r"\d+[A-Z]{0,2}", source.upper()))
    problems += [f"section {n}" for n in sorted(section_numbers(text) - known_sections)]

    lowered = source.lower()
    for citation in dict.fromkeys(CITATION_RE.findall(text)):
        if citation.lower() not in lowered:
            problems.append(f"the case citation '{citation}'")

    # Names cannot be compared across scripts ("रमेश" / "Ramesh").
    if detect_language(source) != "hi":
        for name in dict.fromkeys(_TITLED_NAME_RE.findall(text)):
            if not all(word.lower() in lowered for word in name.split()):
                problems.append(f"the name {name}")

    glossed_source = with_gloss(source)
    glossed_text = with_gloss(text)
    for concept, (said, known) in _COMPILED.items():
        if said.search(glossed_text) and not known.search(glossed_source):
            problems.append(concept)
    return problems
