"""Is this text about a legal matter at all? Keyword based, so it needs no AI call."""

import re

from app.nlp.advice_knowledge import find_topic
from app.nlp.language import gloss

_KEYWORDS = {
    # Case types & actions
    "case", "suit", "petition", "complaint", "fir", "lawsuit", "litigation",
    "divorce", "custody", "maintenance", "alimony", "dowry", "marriage",
    "cheque", "bounce", "fraud", "theft", "assault", "murder", "rape",
    "contract", "breach", "agreement", "injunction", "specific performance",
    "property", "land", "possession", "eviction", "tenant", "landlord",
    "employment", "termination", "wages", "salary", "reinstatement",
    "writ", "mandamus", "certiorari", "habeas corpus", "pil", "fundamental rights",
    "consumer", "refund", "defective", "service deficiency",
    "arbitration", "mediation", "settlement", "decree", "order", "judgment",
    "bail", "anticipatory bail", "arrest", "police", "police station",
    "section", "ipc", "crpc", "cpc", "act", "statute", "notice", "legal notice", "demand notice", "lawyer", "advocate",
    "court", "tribunal", "forum", "commission", "authority",
    "damages", "compensation", "relief", "remedy", "prayer",
    "affidavit", "evidence", "witness", "document", "proof",
    "plaintiff", "defendant", "petitioner", "respondent", "complainant",
    "accused", "appellant",
    # Additional keywords for better coverage
    "filed", "against", "allegation", "fake", "false", "accusation",
    "harassment", "violence", "abuse", "threat", "threatening",
    "separation", "annulment", "restitution", "conjugal",
    "child support", "visitation", "guardianship",
    "adoption", "inheritance", "will", "probate", "succession",
    "partition", "title", "deed", "sale deed", "gift deed", "lease",
    "rent", "ejectment", "trespass", "nuisance",
    "defamation", "libel", "slander", "privacy", "reputation",
    "dishonour", "ni act", "138", "negotiable",
    "stay", "interim", "temporary", "permanent",
    "appeal", "revision", "review", "execution", "warrant", "summons", "counsel", "victim", "accuser",
}

# Everyday words that say nothing on their own: "what will...", "in order", "review this document".
_AMBIGUOUS_KEYWORDS = {
    "will", "act", "order", "document", "review", "title", "temporary", "permanent", "execution", "stay",
}

# Match from the start of a word, otherwise "react" contains "act" and "different" contains
# "rent". Longer keywords also match their inflections ("bounced", "evictions").
_KEYWORD_RE = re.compile(
    r"\b(?:"
    + "|".join(
        re.escape(kw) + (r"\w*" if len(kw) > 4 else r"(?:s|d|ed)?\b")
        for kw in sorted(_KEYWORDS - _AMBIGUOUS_KEYWORDS | {"a will", "the will", "his will", "her will"})
    )
    + ")"
)
_PATTERN_RE = re.compile(r"\bsection\s+\d+|\b(?:vs|versus)\b|\b(?:dv act|hmva)\b")


def is_legally_relevant(text: str) -> bool:
    if not text or len(text.strip()) < 10:
        return False
    lowered = text.lower()
    if _KEYWORD_RE.search(lowered) or _PATTERN_RE.search(lowered):
        return True
    # Hindi and Hinglish: the gloss is only non-empty when a legally meaningful word was used.
    return bool(gloss(text)) or find_topic(text) is not None
