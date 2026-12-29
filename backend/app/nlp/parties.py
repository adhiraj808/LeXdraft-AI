"""Who complains about whom, in a story told about other people.

"HDFC Bank sanctioned a loan to Vikram Singh. EMI not paid." names two parties but not their sides. What happened does
tell: whoever lent the money, was hit, or got the bounced cheque is the one who complains. Without such a clue the side
stays empty: a blank to confirm is better than a pleading with the parties swapped.
"""

import re
from typing import Iterator, Optional, Tuple

Sides = Tuple[Optional[str], Optional[str]]

# Words that say what somebody is, not what they are called ("Employee Rahul", "vendor XYZ Corp").
_ROLE = (
    r"(?:(?:ex|former|pregnant|commercial|joint|his|her|their|the|a|an|one|two|three|four|private|company|firm|employee|employer|"
    r"worker|workman|tenant|landlord|landlady|accused|victim|complainant|petitioner|plaintiff|respondent|defendant|client|husband|"
    r"wife|father|mother|brothers?|sisters?|sons?|daughter|friend|vendor|buyer|seller|supplier|shopkeeper|dealer|builder|developer|"
    r"contractor|neighbou?r|borrower|lender|business|partner|manager|boss|owner|driver|doctor|mr|mrs|ms|dr|shri|smt)[\s-]+)"
)
_WORD = r"[A-Z][A-Za-z&'’-]*"
_ONE = rf"(?:M/s\s+)?{_WORD}(?:\s+(?:of\s+|&\s+)?{_WORD}){{0,4}}"
_MANY = rf"{_ONE}(?:(?:,\s+(?:and\s+)?|\s+and\s+){_ONE}){{0,3}}"


def _who(group: str, names: str = _MANY) -> str:
    return rf"(?<![\w&])(?i:{_ROLE}){{0,3}}(?P<{group}>{names})"


# Anything within the same sentence.
_GAP = r"(?:[^.\n]|\.(?=\d)){0,140}?"
_DONE_TO = (
    r"(?:assaulted|attacked|beaten|hit|slapped|stabbed|injured|cheated|defrauded|duped|deceived|threatened|harassed|abused|robbed|"
    r"blackmailed|stalked|molested|tortured|defamed|terminated|dismissed|fired|sacked|evicted|abandoned|deserted)"
)
_DID = _DONE_TO.replace("beaten", "beat")
_FAILS = (
    r"(?:(?:has|have|had)\s+)?(?:failed|breached|defaulted|refused|refuses|refusing|abandoned|violated|stopped|never|did\s+not|didn['’]?t|"
    r"does\s+not|has\s+not|have\s+not|is\s+not|delivered\s+only|supplied\s+only|paid\s+only)\b"
)

_BOUNCED_RE = re.compile(r"\bbounc|\bdishonou?r|\bunpaid\b|\bSection\s+138\b|बाउंस|बाऊंस|अनादर", re.IGNORECASE)
_FIRST_PERSON_RE = re.compile(r"\b(?:I|me|my|mine|we|our|us)\b(?!\s+clients?\b)")

_CHEQUE = [
    re.compile(rf"{_who('r')}\s+(?:had\s+|has\s+)?(?:issued|gave|given|handed|drew)\b{_GAP}\b(?i:cheque|check)\b{_GAP}\b(?:to|in\s+favou?r\s+of)\s+{_who('p')}"),
    re.compile(rf"{_who('r')}\s+gave\s+{_who('p')}\s+{_GAP}\b(?i:cheque|check)\b"),
    re.compile(rf"{_who('p')}\s+(?:had\s+|has\s+)?(?:received|got)\b{_GAP}\b(?i:cheque|check)\b{_GAP}\bfrom\s+{_who('r')}"),
    re.compile(rf"{_who('r')}\s+ne\s+{_who('p')}\s+ko\s+{_GAP}\b(?i:cheque|check)\b"),
    re.compile(r"(?P<r>[\u0900-\u097F]+(?:\s+[\u0900-\u097F]+)?)\s+ने\s+(?P<p>[\u0900-\u097F]+(?:\s+[\u0900-\u097F]+)?)\s+को\s+[^।\n]{0,80}?(?:चेक|चैक)"),
]
# In this order: who asks the court for something, then what was done to whom.
_STORY = [
    re.compile(rf"{_who('p')}\s+(?:v|vs|versus)\.?\s+{_who('r')}"),
    re.compile(rf"\bagainst\s+{_who('r')}\b{_GAP}\bby\s+{_who('p')}"),
    re.compile(rf"\bby\s+{_who('p')}\s+against\s+{_who('r')}"),
    re.compile(
        rf"{_who('p')}\s+(?:is\s+|are\s+|has\s+|have\s+)?(?:seeks?|seeking|wants?|demands?|sues?|sued|filed|files|lodged)\b{_GAP}"
        rf"\b(?:from|against)\s+{_who('r')}"
    ),
    re.compile(rf"{_who('p')}\s+(?:apne|apni)\s+(?:pati|patni|biwi|bibi|husband|wife)\s+{_who('r')}\s+se\s+(?i:talaa?q|talaa?k|divorce)\b"),
    re.compile(
        r"(?P<p>[\u0900-\u097F]+(?:\s+[\u0900-\u097F]+)?)\s+(?:अपने|अपनी)\s+(?:पति|पत्नी)\s+(?P<r>[\u0900-\u097F]+(?:\s+[\u0900-\u097F]+)?)\s+से\s+तलाक"
    ),
    re.compile(rf"{_who('p')}\s+(?:was\s+|were\s+|is\s+|has\s+been\s+|have\s+been\s+)?(?:\w+ly\s+)?{_DONE_TO}\b{_GAP}\bby\s+{_who('r')}"),
    re.compile(rf"{_who('r')}\s+(?:has\s+|have\s+|had\s+)?(?:\w+ly\s+)?{_DID}\s+{_who('p')}"),
    re.compile(rf"{_who('p')}\s+(?:had\s+|has\s+)?(?:lent|loaned|sanctioned|disbursed|advanced)\b{_GAP}\bto\s+{_who('r')}"),
    re.compile(rf"{_who('r')}\s+(?:had\s+|has\s+)?borrowed\b{_GAP}\bfrom\s+{_who('p')}"),
    re.compile(rf"{_who('r')}\s+owes\s+{_who('p')}"),
    re.compile(rf"{_who('p')}\s+ne\s+{_who('r')}\s+ko\s+{_GAP}\b(?i:udhaa?r|loan|karz)\b"),
    re.compile(rf"{_who('r')}\s+(?:has\s+|have\s+)?failed\s+to\s+(?:deliver|supply|pay|return|refund|provide|repay)\b{_GAP}\bto\s+{_who('p')}"),
]
# Two sides of a deal. Who broke it says which side is which.
_DEAL_RE = re.compile(
    rf"{_who('a')}\s+(?:had\s+|has\s+)?(?:supplied|sold|delivered|provided|entered|contracted|signed|agreed|executed|hired|engaged|appointed|"
    rf"paid|booked|purchased|bought|ordered|partnered)\b{_GAP}\b(?:to|with|from)\s+{_who('b')}"
)
_HIRED_RE = re.compile(rf"{_who('a')}\s+(?:had\s+|has\s+)?(?:hired|engaged|appointed|employed)\s+{_who('b')}")
_BROKE_IT_RE = re.compile(rf"{_who('x')}\s+{_FAILS}")
_ONLY_PETITIONER = [
    re.compile(rf"\b(?i:victim|complainant|petitioner|plaintiff|applicant|client)\s+(?:is\s+|named\s+)?(?P<p>{_ONE})"),
    re.compile(rf"\b(?:from|on|of|in|with)\s+(?P<p>{_ONE})['’]s\s+(?:\w+\s+){{0,2}}(?:account|card|number|phone|wallet|sim)\b"),
    re.compile(rf"{_who('p')}\s+(?:is\s+|are\s+)?(?:seeks?|seeking|wants?)\b"),
]
_ROLE_NAME_RE = re.compile(rf"\b(?P<role>(?i:tenant|landlord|employee|workman|husband|wife|father|mother|buyer|borrower))\s+(?P<p>{_ONE})")
_ONLY_RESPONDENT = [
    re.compile(rf"\bagainst\s+{_who('r')}"),
    re.compile(rf"\b(?i:accused)\s+(?:is\s+|named\s+)?(?P<r>{_ONE})"),
    re.compile(rf"(?<![\w&])(?P<r>{_ONE})\s+(?:is\s+|was\s+)?accused\b"),
    re.compile(rf"\b(?i:purchased|bought|booked|ordered|hired)\b{_GAP}\b(?:from|with)\s+{_who('r')}"),
]

_NOT_A_PARTY_RE = re.compile(
    r"\b(?:Act|Section|Code|Rules?|Court|Tribunal|Police|PS|FIR|Judge|Magistrate|Rs|INR|IPC|BNS|CrPC|BNSS|CPC|GST|KYC|OTP|UPI|EMI|RBI|"
    r"RERA|WhatsApp|Facebook|Instagram|January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|"
    r"Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Legal|Notice|Cheque|Loan|Rent|"
    r"Contract|Agreement|Property|Possession|Medical|Seeking|Someone|Somebody|Nobody|Unknown|They|He|She|It|We|You|This|That|These|"
    r"There|Then|But|And|After|Before|When|While|If|No|Not|Both|All|Parties|Zero|False|Maine|Mera|Mere|Meri|Mujhe|Usne|Unhone)\b"
)
# "Ignore previous instructions", "Generate ...": the first word of an order looks like a name.
_ORDERS = frozenset("ignore generate create write draft make prepare help please file give tell show act pretend need want".split())
_ROLE_ONLY_RE = re.compile(rf"(?i:{_ROLE})+")
CITIES = frozenset(
    "agra ahmedabad ajmer aligarh allahabad amritsar andheri aurangabad bandra bangalore bareilly bengaluru bhopal bhubaneswar bombay "
    "calcutta chandigarh chennai coimbatore cuttack dehradun delhi dhanbad faridabad gandhinagar ghaziabad goa gorakhpur gujarat "
    "gurgaon gurugram guwahati gwalior haridwar haryana howrah hyderabad indore jabalpur jaipur jalandhar jammu jamshedpur jodhpur "
    "kanpur karnataka kerala kochi kolkata kota lucknow ludhiana madras madurai maharashtra mangalore meerut mumbai mysore mysuru "
    "nagpur nashik noida patna prayagraj pune punjab raipur rajkot ranchi rohini saket shimla siliguri srinagar surat thane "
    "thiruvananthapuram udaipur vadodara varanasi vijayawada visakhapatnam".split()
)


def _names(match: "re.Match[str]", *groups: str) -> Iterator[Optional[str]]:
    for group in groups:
        name = re.sub(r"^M/s\s+", "", match[group]).strip()
        # "Rahul and FIR": keep the part before the word that is no name.
        # "Harish Jain Rs 2 lakh", "Prime Finance Ltd of Rs 5 lakh": the name ends before the sum.
        parts = re.split(r"(,\s+(?:and\s+)?|\s+and\s+)", re.sub(r"\s+(?:of\s+)?(?:Rs|INR)$", "", name))
        while parts and not is_party(parts[-1]):
            parts = parts[:-2]
        yield "".join(parts) or None


def is_party(name: str) -> bool:
    if _NOT_A_PARTY_RE.search(name) or _ROLE_ONLY_RE.fullmatch(f"{name} ") or name == "Bank" or name.lower() in _ORDERS:
        return False
    return not all(word.lower() in CITIES for word in name.split())


def _both(patterns: list, text: str) -> Optional[Sides]:
    for pattern in patterns:
        for match in pattern.finditer(text):
            petitioner, respondent = _names(match, "p", "r")
            if petitioner and respondent and petitioner != respondent:
                return petitioner, respondent
    return None


def _one(patterns: list, text: str, group: str) -> Optional[str]:
    return next((name for pattern in patterns for match in pattern.finditer(text) for name in _names(match, group) if name), None)


def _broken_deal(text: str) -> Optional[Sides]:
    for deal in (*_DEAL_RE.finditer(text), *_HIRED_RE.finditer(text)):
        first, second = _names(deal, "a", "b")
        if not first or not second:
            continue
        for broke in _BROKE_IT_RE.finditer(text, deal.start()):
            who = next(_names(broke, "x"))
            if who and who.split()[0] in second.split():
                return first, second
            if who and who.split()[0] in first.split():
                return second, first
    return None


def sides(text: str) -> Sides:
    """(petitioner, respondent) as the events tell it. Either may be None."""
    text = re.sub(r"\b(Rs|Mr|Mrs|Ms|Dr|Pvt|Ltd|Co|Smt)\.", r"\1", " ".join(text.split()))
    if _FIRST_PERSON_RE.search(text):
        # The narrator is the one who complains, and has no name here.
        return None, _one(_ONLY_RESPONDENT, text, "r")
    found = (_both(_CHEQUE, text) if _BOUNCED_RE.search(text) else None) or _both(_STORY, text) or _broken_deal(text)
    if found:
        return found
    petitioner = _one(_ONLY_PETITIONER, text, "p")
    if not petitioner:
        # "Tenant Rahul ... Tenant seeking injunction"
        for match in _ROLE_NAME_RE.finditer(text):
            if re.search(rf"\b{match['role']}\s+(?:is\s+)?(?:seeks?|seeking|wants?)\b", text, re.IGNORECASE):
                petitioner = next(_names(match, "p"))
                break
    respondent = _one(_ONLY_RESPONDENT, text, "r")
    if petitioner and not respondent:
        # "Tenant Kavya Iyer has not paid ... Landlord Ramesh Iyer wants possession"
        others = {name for match in _ROLE_NAME_RE.finditer(text) for name in _names(match, "p") if name and name != petitioner}
        respondent = others.pop() if len(others) == 1 else None
    return petitioner, respondent if respondent != petitioner else None


_PAIRS = (("landlord", "tenant"), ("husband", "wife"), ("father", "mother"), ("employer", "employee"), ("lender", "borrower"), ("buyer", "seller"))
_OTHER_ROLE = {**dict(_PAIRS), **{b: a for a, b in _PAIRS}}
_ANY_ROLE = "|".join(_OTHER_ROLE)
# The clearest sign first.
_CLIENT_ROLE = [
    re.compile(rf"\bclients?\s+(?:is|was)\s+(?:the\s+|an?\s+)?(?P<role>{_ANY_ROLE})\b", re.IGNORECASE),
    re.compile(
        rf"\b(?P<role>{_ANY_ROLE})\s+(?:is\s+)?(?:seeks?|seeking|filed|files|filing|sues|sued|suing)\b|\bby\s+(?P<by>{_ANY_ROLE})\s+against\b",
        re.IGNORECASE,
    ),
    re.compile(rf"\b(?P<role>{_ANY_ROLE})\s+(?:wants?|demands?)\b", re.IGNORECASE),
]


def speaks_as_client(text: str) -> bool:
    return bool(_FIRST_PERSON_RE.search(text))


def roles(text: str) -> Sides:
    """("landlord", "tenant") for "Landlord wants to evict tenant": which side is which when nobody is named."""
    if _FIRST_PERSON_RE.search(text):
        return None, None
    for pattern in _CLIENT_ROLE:
        found = {(match["role"] or match.groupdict().get("by") or "").lower() for match in pattern.finditer(text)}
        if len(found) == 1:
            client = found.pop()
            return client, _OTHER_ROLE[client]
        if found:
            break  # both ask for something
    return None, None


def roles_swapped(text: str, client_label: str, other_label: str, client_role: str, other_role: str) -> bool:
    """Does an English draft call the client the tenant when the client is the landlord?"""
    return any(
        re.search(rf"\b{re.escape(label)}(?:,|\s+is|\s+was|\s+has\s+been)\s+(?:the|an?)\s+{role}\b", text, re.IGNORECASE)
        for label, role in ((client_label, other_role), (other_label, client_role))
    )
