"""Hindi / Hinglish support that needs no network and no model.

People describe a dispute in English, in Hindi ("मेरे मकान मालिक ने...") or in Hinglish
("mere makaan malik ne..."). The rest of the pipeline (relevance check, classifier, regex NER)
only knows English words, so this module

* detects which of the three was used (`detect_language`),
* translates the legally meaningful words into the English terms those components look for
  (`gloss`), without touching the user's own sentence,
* reads amounts, dates and explicitly named parties written the Hindi way.
"""

import re
import unicodedata
from typing import Dict, List, Literal, Optional, Set, Tuple

Language = Literal["en", "hi", "hinglish"]
LANGUAGE_NAMES = {"en": "English", "hi": "Hindi (Devanagari script)", "hinglish": "Hinglish (Hindi in Roman script)"}

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_LATIN_RE = re.compile(r"[A-Za-z]")
_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
# AI models like the non-breaking hyphen: "Forty\u2011two thousand".
_ONE_HYPHEN = str.maketrans("\u2010\u2011", "--")

# Hindi function words in Roman script. None of them is an English word, so two are enough evidence.
_HINGLISH_WORDS = frozenset(
    """hai hain nahi nahin mera meri mere mujhe mujhko hum humne hamara hamari hamare uska uski uske
    usne usko unhone unka unki isne iska iski kya kyun kyunki kaise kaisa kab kahan kaun
    raha rahe rahi gaya gayi gaye tha thi kiya kiye karna karne karta karti karte karo kare karke karwana
    diya diye dena dene deta deti liya liye lena leta hua hui hue hoga hogi honge chahiye chahta chahti
    aur lekin magar toh mein maine tumne aapne aap apna apni apne wala wali wale paise paisa rupaye rupay
    saal mahine mahina din kal abhi pehle baad saath bhai bhi sirf bahut kuch koi agar phir wapas jaise
    sakta sakti sakte lagta batao bataiye bataye milega milta milegi dhokha zameen jameen makaan kiraya
    naukri talaq shaadi shadi pati patni khilaf kabza yeh woh ghar beta beti pitaji hota hoti karwa
    ne ko ka ki ke se""".split()
)
_WORD_RE = re.compile(r"[a-z]+")
# `\b` fails next to Devanagari vowel signs (they are not \w), so Hindi words end with this instead.
_END = r"(?![\u0900-\u097F])"


def detect_language(text: str) -> Language:
    """'hi' for Devanagari, 'hinglish' for Hindi in Roman letters, otherwise 'en'."""
    text = text or ""
    devanagari = len(_DEVANAGARI_RE.findall(text))
    if devanagari and devanagari * 3 >= len(_LATIN_RE.findall(text)):
        return "hi"
    words = _WORD_RE.findall(text.lower())
    hits = [w for w in words if w in _HINGLISH_WORDS]
    if len(set(hits)) >= 2 and len(hits) * 12 >= len(words):
        return "hinglish"
    return "en"


def unwrap(text: str) -> str:
    """Join lines that were only broken because they were long (text pasted from a PDF or an e-mail)."""
    joined = ""
    for line in text.splitlines():
        long_line = len(joined.rsplit("\n", 1)[-1].rstrip()) >= 50 and joined.rstrip()[-1] not in ".!?:;।"
        joined += (" " if long_line and line.strip() else "\n") + line.strip() if joined else line.strip()
    return joined


def normalize(text: str) -> str:
    """One spelling per letter (ड़ can be typed as one character or two), ASCII digits and one kind of hyphen.

    The Hindi words in this file are stored in the same form.
    """
    return unicodedata.normalize("NFC", text or "").translate(_DEVANAGARI_DIGITS).translate(_ONE_HYPHEN)


# (pattern, English terms the classifier / relevance check / knowledge base already understand).
# Roman spellings vary a lot, so the patterns accept the usual variants.
_LEXICON: List[Tuple[str, str]] = [
    # criminal
    (r"\bdhok[h]?a(?:dhadi|dhari)?\b|\bthag(?:i|ee)?\b|\bfarz(?:i|ee)\b|धोखा|धोखाधड़ी|ठगी|फर्जी", "cheating fraud"),
    (r"\bchor(?:i|ee)?\b|\bchura(?:ya|yi|ye|kar|ke|li|liya|liye)?\b|चोरी|चुरा|चोर" + _END, "theft"),
    (r"\bmaar\s?(?:peet|pit|pitai)\b|\bmaara\b|\bpeeta\b|\bpita(?:i|yi)\b|मारपीट|पिटाई|मारा", "assault"),
    (r"\bdhamk[iy]\w*|धमकी|धमका", "threat criminal intimidation"),
    (r"\bqat(?:a)?l\b|\bkhoon\b|\bhatya\b|हत्या|क़त्ल|कत्ल", "murder"),
    (r"\bgiraft\w*|गिरफ्तार|गिरफ़्तार", "arrest"),
    (r"\bzamanat\b|\bjamanat\b|ज़मानत|जमानत", "bail"),
    (r"\bthan[ae]\b|\bthane\b|\bpulis\b|थाना|थाने|पुलिस", "police"),
    (r"एफ\.?\s?आई\.?\s?आर|प्राथमिकी", "fir"),
    (r"\bmujrim\b|\baaropi\b|आरोपी|अभियुक्त", "accused"),
    # cheque / money
    (r"चेक|\bchek\b|\bcheck\s+(?:\w+\s+){0,2}?(?:bounce|return|diya|kaat|kata|wapas|vapas)|\b(?:ka|ke|ek)\s+check\b|\bcheck\s+(?:ka|ke|ki)\b", "cheque"),
    (r"बाउंस|\bbaunc\w*", "bounced dishonoured"),
    (r"\budh?aar\b|\bkarz\w*|\bqarz\w*|उधार|कर्ज|क़र्ज़", "loan money lent recovery"),
    (r"बैंक", "bank"),
    (r"डिपॉज़िट|डिपॉजिट|डिपोज़िट|डिपोजिट|डिपाजिट|सिक्योरिटी\s+(?:मनी|राशि|के पैसे)", "security deposit"),
    (r"\b[h]?aspatal\b|अस्पताल|इलाज|\bilaaj\b", "hospital medical"),
    (r"\bgaa?di\b|गाड़ी|गाड़ी|वाहन|(?<![\u0900-\u097F])(?:कार|ट्रक|बाइक|मोटरसाइकिल|स्कूटर|स्कूटी)(?![\u0900-\u097F])", "vehicle"),
    (r"\bbac+h+(?:c?h)?[aeoi]\w*|बच्च[ाेी]|बच्च|संतान", "child"),
    (r"\braseed\b|रसीद|\bbill\b|बिल|इनवॉइस|इनवाइस" + _END, "receipt bill"),
    (r"गवाह|\bgawah\b|\bgavah\b", "witness"),
    (r"व्हाट्सएप|व्हाट्सऐप|वॉट्सऐप", "whatsapp"),
    (r"\bpais[ae]\s+(?:wapas\s+)?(?:nahi|nahin|nhi)\b|पैसे?\s+(?:वापस\s+)?नहीं|रुपये?\s+(?:वापस\s+)?नहीं", "recovery of money"),
    # family
    (r"\btal+a(?:q|k)\w*|तलाक|तलाक़", "divorce"),
    (r"\bshaa?di\b|\bvivah\b|शादी|विवाह", "marriage"),
    (r"\bpati\b|पति" + _END, "husband"),
    (r"\bpatni\b|\bbiwi\b|\bbivi\b|पत्नी|बीवी", "wife"),
    (r"\bdahe?j\b|दहेज", "dowry"),
    (r"\bsasural\w*|\bsaas\b|\bsasur\b|ससुराल|ससुर|सास" + _END, "in-laws dowry"),
    (r"\bgu[sz]ara\b|\bbharan\s?poshan\b|गुजारा|गुज़ारा|भरण[- ]?पोषण", "maintenance"),
    (r"\bbac+h+(?:c?h)?[aeoi]\w*\s+ki\s+(?:custody|kastadi)|बच्चे?\s+की\s+(?:कस्टडी|अभिरक्षा)|कस्टडी", "child custody"),
    (r"\bgharelu\s+hinsa\b|घरेलू\s+हिंसा", "domestic violence"),
    # property / tenancy
    (r"\bz[ae]{1,2}meen\b|\bj[ae]{1,2}meen\b|\bzamin\b|\bjamin\b|\bplot\b|ज़मीन|जमीन|भूमि|प्लॉट", "land property"),
    (r"\bmaka?an\b|\bmakaan\b|मकान", "house property"),
    (r"\bkabz[ae]\b|\bqabza\b|कब्ज़ा|कब्जा|क़ब्ज़ा", "possession encroachment"),
    (r"\bkira+y?e?dar\w*|किराएदार|किरायेदार", "tenant"),
    (r"\bmaka?an\s?mali?k\w*|\bmakaan\s?maali?k\w*|मकान\s?मालिक", "landlord"),
    (r"\bkira+y[ae]\b|किराया|किराये", "rent"),
    (r"\bbatwara\b|\bbantwara\b|\bhissa\b|बंटवारा|बँटवारा|हिस्सा", "partition share"),
    (r"\bvir[a]?sat\b|\bvaris\w*|\bwaris\w*|\bjaaydaad\b|\bjaydad\b|विरासत|वारिस|जायदाद", "inheritance property"),
    (r"\bwasiyat\b|\bvasiyat\b|वसीयत", "a will inheritance"),
    # work
    (r"\bnau?kri\b|नौकरी", "employment"),
    (r"\bnau?kri\s+se\s+(?:nikal|nikaal)\w*|\bkaam\s+se\s+(?:nikal|nikaal)\w*|नौकरी\s+से\s+निकाल|काम\s+से\s+निकाल", "termination"),
    (r"\btank?h?wa+h?\b|\btankha\b|\bpagaar\b|तनख्वाह|तनख़्वाह|वेतन|पगार|सैलरी", "salary wages"),
    # consumer / cyber / accident
    (r"\bupbhokta\b|\bgr[a]?hak\b|उपभोक्ता|ग्राहक", "consumer"),
    (r"\bkharab\s+(?:saman|samaan|product|maal)\b|खराब\s+(?:सामान|माल)", "defective goods consumer"),
    (r"\bkhate?\s+se\s+pais\w+|\bo\.?t\.?p\b|खाते\s+से\s+पैसे|ओटीपी|साइबर", "cyber fraud bank account"),
    (r"\bdurghatna\b|\baccident\b|दुर्घटना|एक्सीडेंट", "accident"),
    # court words
    (r"\badalat\b|\bkachehri\b|अदालत|न्यायालय|कोर्ट", "court"),
    (r"\bvakee?l\b|\bwakee?l\b|वकील|अधिवक्ता", "lawyer"),
    (r"\bmukadma\b|\bmukaddama\b|\bkanoon\w*|\bqanoon\w*|मुकदमा|मुक़दमा|कानून|क़ानून|धारा|केस" + _END, "legal case"),
    (r"नोटिस|\bnotice\s+(?:bheja|diya|di|bhej)\w*", "legal notice"),
    (r"\bshikaya?t\b|शिकायत", "complaint"),
    (r"\bhar+jan[ae]\b|\bmuaa?vja\b|\bmuavza\b|हर्जाना|मुआवज़ा|मुआवजा", "compensation damages"),
    (r"\bregistry\b|रजिस्ट्री|बैनामा|\bbainama\b", "registered sale deed"),
    (r"\bsamjhaut[ae]\b|\bik?raar\w*|\banubandh\b|समझौता|अनुबंध|इकरार", "agreement contract"),
    (r"\bhiraasat\b|\bhirasat\b|हिरासत", "detention arrest"),
    (r"\bbadnaam\w*|\bmaan\s?haa?ni\b|बदनाम|मानहानि", "defamation"),
]
_LEXICON_RE = [(re.compile(pattern, re.IGNORECASE), terms) for pattern, terms in _LEXICON]


def gloss(text: str) -> str:
    """English legal terms for the Hindi/Hinglish words in `text` ('' when there are none)."""
    text = normalize(text)
    found: Dict[str, None] = {}
    for pattern, terms in _LEXICON_RE:
        if pattern.search(text):
            found.setdefault(terms)
    return " ".join(found)


def with_gloss(text: str) -> str:
    """The text plus its English legal terms: what the keyword-based components should read."""
    extra = gloss(text)
    return f"{normalize(text)}\n{extra}" if extra else text


# ── Amounts ──────────────────────────────────────────────────────────────────

_UNITS = {
    "lakh": 1_00_000, "lakhs": 1_00_000, "lac": 1_00_000, "lacs": 1_00_000, "लाख": 1_00_000,
    "crore": 1_00_00_000, "crores": 1_00_00_000, "karod": 1_00_00_000, "karor": 1_00_00_000,
    "करोड़": 1_00_00_000,
    "sau": 100, "सौ": 100, "hundred": 100, "hazar": 1000, "hazaar": 1000, "hajar": 1000, "hajaar": 1000, "thousand": 1000, "हजार": 1000, "हज़ार": 1000,
}  # fmt: skip
_NUMBER_WORDS = {
    "ek": 1, "do": 2, "teen": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5, "chhe": 6, "cheh": 6, "saat": 7,
    "aath": 8, "nau": 9, "das": 10, "pandrah": 15, "bees": 20, "pachees": 25, "tees": 30, "chalis": 40,
    "pachas": 50, "pachaas": 50, "sau": 100, "dedh": 1.5, "dhai": 2.5,
    "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5, "छह": 6, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10,
    "पंद्रह": 15, "बीस": 20, "पच्चीस": 25, "तीस": 30, "चालीस": 40, "पचास": 50, "डेढ़": 1.5, "ढाई": 2.5,
}  # fmt: skip
_EN_ONES = ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
_EN_TEENS = ("ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen")
_NUMBER_WORDS.update({word: value for value, word in enumerate(_EN_ONES + _EN_TEENS, 1)})
for _value, _tens in enumerate(("twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"), 2):
    _NUMBER_WORDS[_tens] = _value * 10
    for _one, _word in enumerate(_EN_ONES, 1):
        _NUMBER_WORDS[f"{_tens} {_word}"] = _NUMBER_WORDS[f"{_tens}-{_word}"] = _value * 10 + _one
# Hindi has a word of its own for every number up to 99; "/" separates spellings of the same one.
_HINDI_1_TO_99 = (
    "एक दो तीन चार पांच/पाँच छह/छः/छे सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह/पन्द्रह सोलह सत्रह अठारह उन्नीस बीस "
    "इक्कीस बाईस/बाइस तेईस/तेइस चौबीस पच्चीस छब्बीस सत्ताईस/सत्ताइस अट्ठाईस/अट्ठाइस/अठाईस उनतीस/उन्तीस तीस "
    "इकतीस/इकत्तीस बत्तीस तैंतीस/तेंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस "
    "इकतालीस बयालीस तैंतालीस चौवालीस/चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास "
    "इक्यावन बावन तिरेपन/तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन/अठावन उनसठ साठ "
    "इकसठ बासठ तिरसठ/तिरेसठ चौंसठ/चौसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर "
    "इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी/उन्यासी अस्सी "
    "इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी/अठासी नवासी नब्बे "
    "इक्यानवे/इक्यानबे बानवे/बानबे तिरानवे/तिरानबे चौरानवे/चौरानबे पचानवे/पंचानवे/पचानबे छियानवे/छियानबे "
    "सत्तानवे/सत्तानबे अट्ठानवे/अठानवे/अट्ठानबे निन्यानवे/निन्यानबे"
)
for _value, _spellings in enumerate(_HINDI_1_TO_99.split(), 1):
    _NUMBER_WORDS.update({word: _value for word in _spellings.split("/")})
_NUMBER_WORDS.update({
    "gyarah": 11, "barah": 12, "baarah": 12, "terah": 13, "chaudah": 14, "solah": 16, "satrah": 17, "atharah": 18,
    "unnis": 19, "saath": 60, "sattar": 70, "pachhattar": 75, "pachattar": 75, "assi": 80, "nabbe": 90,
    "paintees": 35, "paintis": 35, "paintalis": 45, "paintalees": 45, "pachpan": 55, "painsath": 65,
})  # fmt: skip
# "saadhe teen lakh" is 3.5 lakh, "sawa do lakh" 2.25 lakh, "paune do lakh" 1.75 lakh.
for _word, _value in list(_NUMBER_WORDS.items()):
    if isinstance(_value, int) and _value < 100:
        for _before, _part in (("साढ़े", 0.5), ("साढे", 0.5), ("सवा", 0.25), ("पौने", -0.25)) if _word[0] > "ऀ" else (
            ("saadhe", 0.5), ("sadhe", 0.5), ("saade", 0.5), ("sade", 0.5), ("sawa", 0.25), ("sava", 0.25), ("paune", -0.25),
        ):  # fmt: skip
            _NUMBER_WORDS[f"{_before} {_word}"] = _value + _part
_NUMBER_WORDS.update({"सवा": 1.25, "sawa": 1.25, "sava": 1.25})
_CURRENCY = r"(?:rs\.?|inr|₹|रु\.?)"
_CURRENCY_AFTER = r"(?:rupees?|rupaye|rupay|rupaiya|rs\b\.?|रुपये|रुपए|रुपया|रूपये|रु\.?)"
_NUM = r"\d[\d,]*(?:\.\d+)?"
_UNIT_ALT = "|".join(sorted(map(re.escape, _UNITS), key=len, reverse=True))
_WORD_ALT = "|".join(sorted(map(re.escape, _NUMBER_WORDS), key=len, reverse=True))
# "25000 mahina", "60000 deposit", "salary 25000", "500/-": money without the word rupees. A year is not money.
_BARE = r"(?!(?:19|20)\d\d(?!\d))\d[\d,]{2,8}(?![\d,]*\d)"
_MONTH_WORD = r"(?:month|monthly|mahina|maheena|mahine|महीना|महीने|माह)"
_PAY_WORD = r"(?:salary|wages?|vetan|tankhwah?|kiraya|rent|वेतन|तनख्वाह|किराया)"
_SUM_WORD = r"(?:deposit|advance|fees?|loan|udhaar?|karz|emi|paise|paisa|amount|rakam|raqam|जमा|एडवांस|फीस|उधार|कर्ज|पैसे|राशि)"
_AMOUNT_RE = re.compile(
    rf"(?<![\w.])(?:{_CURRENCY}\s*(?P<n1>{_NUM})(?:\s*(?P<u1>{_UNIT_ALT})(?!\w))?"
    rf"|(?P<n2>{_NUM}|(?:{_WORD_ALT})(?=\s))\s*(?P<u2>{_UNIT_ALT})(?!\w)"
    rf"|(?P<n4>\d+)k(?!\w)|(?P<n3>{_NUM})\s*{_CURRENCY_AFTER}|(?P<n7>{_NUM})\s*/-"
    rf"|(?:rupees|rupaye|रुपये|रुपए|रूपये)\s*(?P<n8>{_BARE})"
    rf"|(?P<n5>{_BARE})\s*(?:(?:per|a|har|ka|ki|ke|हर|प्रति|का|की|के)\s+|/\s*)?(?:{_MONTH_WORD}|{_PAY_WORD}|{_SUM_WORD})(?!\w)"
    rf"|(?:{_PAY_WORD}|{_SUM_WORD})\s*(?:of|is|was|thi|tha|hai|था|थी|है|[:=-])?\s*(?P<n6>{_BARE})(?!\s*(?:days?|din|years?|saal|km)\b))",
    re.IGNORECASE,
)


_RUPEES_FOLLOW_RE = re.compile(rf"\s*(?:{_CURRENCY_AFTER}|/-)", re.IGNORECASE)


def amounts_in(text: str) -> List[int]:
    """Every rupee amount in the text, in order: 'Rs. 5,00,000', '5 lakh', 'पांच लाख', '50 hazaar', '900 rupaye'."""
    text = normalize(text)
    values: List[int] = []
    last_end, last_unit = -1, 0  # to read "2 lakh 50 hazaar" as one amount
    for m in _AMOUNT_RE.finditer(text):
        number = next((m[n] for n in ("n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8") if m[n]), "").lower()
        unit = 1000 if m["n4"] else _UNITS.get((m["u1"] or m["u2"] or "").lower(), 1)
        base = _NUMBER_WORDS.get(number)
        if base is None:
            try:
                base = float(number.replace(",", ""))
            except ValueError:
                continue
        value = round(base * unit)
        # "12 hazaar 5 sau" and "paanch sau rupaye" are money, "do sau log" is not.
        between = text[last_end : m.start()].strip().lower()
        goes_on = values and unit < last_unit and (not between or (between == "and" and number in _NUMBER_WORDS))
        if unit == 100 and not goes_on and not _RUPEES_FOLLOW_RE.match(text, m.end()):
            continue
        if value > 0:
            if m["n2"] and goes_on:
                values[-1] += value
            else:
                values.append(value)
            last_end, last_unit = m.end(), unit
    return list(dict.fromkeys(values))


_PER_MONTH_RE = re.compile(rf"\s*(?:/-)?\s*(?:(?:per|a|har|हर|प्रति)\s+|/\s*)?{_MONTH_WORD}(?!\w)", re.IGNORECASE)
_RATE_WORD_RE = re.compile(rf"(?:{_MONTH_WORD}|{_PAY_WORD})", re.IGNORECASE)


def monthly_amounts(text: str) -> Set[int]:
    """Salaries and rents ("25000 mahina", "salary Rs. 25,000"): a rate, not the sum in dispute."""
    text = normalize(text)
    found: Set[int] = set()
    for m in _AMOUNT_RE.finditer(text):
        words_before = " ".join(re.split(r"[.,;।\n]", text[: m.start()])[-1].split()[-2:])
        if _PER_MONTH_RE.match(text, m.end()) or _RATE_WORD_RE.search(m[0]) or _RATE_WORD_RE.search(words_before):
            found.update(amounts_in(m[0]))
    return found


_MONTHS_COUNT_RE = re.compile(rf"(?<![\w,.])(?P<n>\d{{1,2}}|{_WORD_ALT})\s+(?:months?|{_MONTH_WORD}|महीनों)(?!\w)", re.IGNORECASE)


def arrears_in(text: str) -> Set[int]:
    """"3 mahine se salary nahi mili, 25000 mahina hai" also says Rs. 75,000, without the user doing the sum."""
    text = normalize(text)
    months = [_NUMBER_WORDS.get(m["n"].lower()) or float(m["n"]) for m in _MONTHS_COUNT_RE.finditer(text)]
    return {round(rate * count) for rate in monthly_amounts(text) for count in months}


def format_inr(value: int, language: str = "en") -> str:
    """500000 -> 'Rs. 5,00,000' or '5,00,000 रुपये' (Indian digit grouping)."""
    digits = str(int(value))
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        head = re.sub(r"(?<=\d)(?=(?:\d\d)+$)", ",", head)
        digits = f"{head},{tail}"
    return f"{digits} रुपये" if language == "hi" else f"Rs. {digits}"


# ── Dates ────────────────────────────────────────────────────────────────────

_MONTHS = {
    1: r"jan(?:uary)?|janvari|जनवरी", 2: r"feb(?:ruary)?|farvari|फरवरी|फ़रवरी", 3: r"mar(?:ch)?|मार्च",
    4: r"apr(?:il)?|अप्रैल", 5: r"may|mai|मई", 6: r"june?|joon|जून", 7: r"july?|julai|जुलाई",
    8: r"aug(?:ust)?|agast|अगस्त", 9: r"sept?(?:ember)?|sitambar|सितंबर|सितम्बर",
    10: r"oct(?:ober)?|aktubar|अक्टूबर|अक्तूबर", 11: r"nov(?:ember)?|navambar|नवंबर|नवम्बर",
    12: r"dec(?:ember)?|disambar|दिसंबर|दिसम्बर",
}  # fmt: skip
_MONTH_ALT = "|".join(f"(?P<m{number}>{names})" for number, names in _MONTHS.items())
_DATE_WORDS_RE = re.compile(
    rf"(?<!\w)(?:(?P<day>\d{{1,2}})(?:st|nd|rd|th)?[\s/-]+)?(?:{_MONTH_ALT})(?:[\s,/-]+(?P<day2>\d{{1,2}})(?=\s*,))?"
    r"[\s,/-]+(?P<year>\d{4})(?!\d)",
    re.IGNORECASE,
)
_DATE_NUMERIC_RE = re.compile(r"(?<!\d)(?:(\d{4})-(\d{1,2})-(\d{1,2})|(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}))(?!\d)")

DateKey = Tuple[int, int, int]  # (year, month, day); day 0 = not stated

_MONTH_NAMES = {
    "en": "January February March April May June July August September October November December".split(),
    "hi": "जनवरी फरवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split(),
}


def format_date(date: DateKey, language: str = "en") -> str:
    """(2024, 3, 15) -> '15 March 2024' or '15 मार्च 2024'."""
    year, month, day = date
    name = _MONTH_NAMES["hi" if language == "hi" else "en"][month - 1]
    return f"{day} {name} {year}" if day else f"{name} {year}"


def with_hindi_months(text: str) -> str:
    """'5 May 2018 को' -> '5 मई 2018 को', for a Hindi draft."""
    for english, hindi in zip(_MONTH_NAMES["en"], _MONTH_NAMES["hi"]):
        text = re.sub(rf"(?<=\d ){english}(?=,? \d{{4}})", hindi, text)
    return text


def dates_in(text: str) -> List[DateKey]:
    """Every calendar date in the text, whichever way it is written, so two spellings compare equal."""
    text = normalize(text)
    found: Dict[DateKey, None] = {}
    for m in _DATE_WORDS_RE.finditer(text):
        month = next(number for number in _MONTHS if m[f"m{number}"])
        found.setdefault((int(m["year"]), month, int(m["day"] or m["day2"] or 0)))
    for m in _DATE_NUMERIC_RE.finditer(text):
        y, mo, d = (m[1], m[2], m[3]) if m[1] else (m[6], m[5], m[4])
        if 1 <= int(mo) <= 12 and 1 <= int(d) <= 31:
            found.setdefault((int(y), int(mo), int(d)))
    return list(found)


# Dates of something other than the event the case is about.
_BACKGROUND_DATE_RE = re.compile(
    r"\b(?:join(?:ed|ing)?|appointed|hired|married|marriage|wedding|shaa?di|vivah|born|birth|janm|janam|notice|hearing|sunwai|"
    r"peshi|agreement|contract|engaged|naukri)\b|शादी|विवाह|जन्म|नोटिस|सुनवाई|पेशी|ज्वाइन|जॉइन|नियुक्त|नौकरी|अनुबंध|समझौता|करार",
    re.IGNORECASE,
)
# "Naukri se 3 May 2024 ko nikala", "breached the contract on ...": the dispute itself after all.
_DISPUTE_RE = re.compile(r"\b(?:breach|broke|violat|terminat|dismiss|fired|nika+l|tod\b|todi\b|toda\b)|उल्लंघन|निकाल|तोड़|बर्खास्त", re.IGNORECASE)
# A comma or full stop inside a date ("March 15, 2024", "15.03.2024") does not end a clause.
_CLAUSE_END_RE = re.compile(
    r"[।!?;\n]|\.(?=\s)|(?<!\d\d\d\d),(?=\s)(?!\s*\d{4}\b)|\b(?:and|but|aur|lekin)\b|(?<!\S)(?:और|लेकिन)(?!\S)", re.IGNORECASE
)


def event_dates(text: str) -> List[DateKey]:
    """Full dates that may be the day of the dispute: not the day of joining, of the marriage, of a notice..."""
    clauses = [
        clause for clause in _CLAUSE_END_RE.split(text) if not _BACKGROUND_DATE_RE.search(clause) or _DISPUTE_RE.search(clause)
    ]
    return [date for date in dates_in("\n".join(clauses)) if date[2]]


# "I", "my" and so on: a pleading speaks about the client, so such a text can only be quoted.
FIRST_PERSON = {
    "en": re.compile(r"\b(?:I|[Mm]y|[Mm]e|[Ww]e|[Oo]ur)\b"),
    "hi": re.compile(r"(?<![\u0900-\u097F])(?:मैं|मैंने|मेरा|मेरी|मेरे|मुझे|मुझसे|हम|हमने|हमें|हमारा|हमारी|हमारे)(?![\u0900-\u097F])"),
}


def in_own_words(text: str, draft_language: str) -> bool:
    """Whether a draft in this language can only quote the text: other language, or told by the client themselves."""
    language = detect_language(text)
    return language != draft_language or bool(FIRST_PERSON[language].search(text))


# ── Parties named in Hindi / Hinglish ────────────────────────────────────────

_ROMAN_NAME = r"(?-i:[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})"
# Up to three words, none of them a function word ("... और सुरेश शर्मा के खिलाफ" names only सुरेश शर्मा).
_NOT_A_NAME = r"(?!(?:और|या|ने|को|से|के|का|की|में|मैं|मैंने|मुझे|मेरा|मेरे|मेरी|है|हैं|पर|कि|वह|उस|इस|अब|हम|यह|उसके)" + _END + ")"
_HINDI_WORD = _NOT_A_NAME + r"(?<![\u0900-\u097F])[\u0900-\u097F]+"
_HINDI_NAME = rf"{_HINDI_WORD}(?:\s+{_HINDI_WORD}){{0,2}}?"
_OPPONENT = (
    r"maka?an\s?maali?k|makaan\s?malik|landlord|kira+y?e?dar|tenant|pad?o[sd]i|padosi|boss|malik|company|builder|dost|"
    r"bhai|pati|patni|husband|wife|sasur|saas|thekedar|contractor|duka+n\s?da+r"
)
_OPPONENT_HI = r"मकान\s?मालिक|किराएदार|किरायेदार|पड़ोसी|पड़ोसी|मालिक|बिल्डर|दोस्त|भाई|पति|पत्नी|ससुर|सास|ठेकेदार|दुकानदार"
# Hindi script has no capitals, so a bare word before "ने मुझे" may be "कंपनी" or "पुलिस". With a surname it is a person.
_SURNAME_HI = (
    r"शर्मा|वर्मा|कुमार|कुमारी|सिंह|यादव|गुप्ता|खान|ख़ान|देवी|पटेल|मिश्रा|मिश्र|पांडे|पाण्डेय|तिवारी|चौधरी|जैन|अग्रवाल|"
    r"अंसारी|शेख|अली|मेहता|मल्होत्रा|कपूर|चौहान|राठौर|राठौड़|सक्सेना|श्रीवास्तव|त्रिपाठी|दुबे|जोशी|नायर|रेड्डी|राव|दास|"
    r"मंडल|घोष|बनर्जी|मुखर्जी|ठाकुर|सोनी|मीणा|गुर्जर|जाट|कौर|बेगम|पाल|नाथ|प्रसाद|लाल|राम"
)
_FULL_NAME_HI = (
    rf"{_HINDI_WORD}(?:\s+(?:कुमार|कुमारी|सिंह|चंद|लाल|राम|मोहन|प्रसाद|नाथ|देवी|बाई))?\s+(?:{_SURNAME_HI}){_END}"
)
_NOT_A_PERSON = (
    r"(?!(?:Main|Mai|Mein|Mujhe|Usne|Unhone|Inhone|Kisi|Police|Bank|Company|Court|Judge|Sarkar|Boss|Landlord|Builder|"
    r"Tenant|Malik|Makan|Makaan|Kirayedar|Padosi|Pati|Patni|Husband|Wife|Sasur|Saas|Aur|Phir|Kal|Aaj|The|My)\b)"
)
# "X ne mujhe bataya" names a source or a witness, not the other side.
_NOT_AGAINST_ME = r"(?!.{0,40}\b(?:bataya|batayi|kaha|madad|help|salah)\b)"
_NOT_AGAINST_ME_HI = r"(?!.{0,40}(?:बताया|बताई|कहा|मदद|सलाह))"
_PETITIONER_RE = [
    re.compile(rf"\b(?:main|mai|mein)\s*,?\s+(?-i:{_NOT_A_PERSON})(?P<n>{_ROMAN_NAME})\s*(?:,|\bh(?:oo|u)n?\b)", re.IGNORECASE),
    re.compile(rf"\bI\s*,\s*(?P<n>{_ROMAN_NAME})\s*,"),
    re.compile(r"\bI\s+am\s+(?P<n>(?-i:[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2}))\b"),
    re.compile(rf"मैं\s*,?\s+(?P<n>{_FULL_NAME_HI})\s*(?:,|हूँ|हूं)"),
    re.compile(rf"\bmera\s+naam\s+(?P<n>{_ROMAN_NAME})", re.IGNORECASE),
    re.compile(rf"\bmy\s+name\s+is\s+(?P<n>{_ROMAN_NAME})", re.IGNORECASE),
    re.compile(rf"मेरा\s+नाम\s+(?P<n>{_HINDI_NAME})\s+(?:है|हैं)"),
]
# "Rahul ne 12 May 2025 ko mere ghar se ..."
_WHEN = r"(?:(?:\d{1,2}[\s./-]+(?:\w+[\s./-]+)?\d{2,4}\s+(?:ko|mein|me)|kal|parso|pichle\s+\w+)\s+)?"
_WHEN_HI = r"(?:(?:(?:दिनांक\s+)?\d{1,2}[\s./-]+(?:\S+[\s./-]+)?\d{2,4}\s+(?:को|में)|कल|परसों|पिछले\s+\S+)\s+)?"
# People one only quarrels with on one's own account, so "makaan malik Mohan Lal ne ..." needs no "mere".
_ADVERSARY = r"maka?an\s?maali?k|makaan\s?malik|landlord|kira+y?e?dar|tenant|boss|builder|thekedar|contractor|employer|neighbou?r|pad?o[sd]i|duka+n\s?da+r|shopkeeper"
_ADVERSARY_HI = r"मकान\s?मालिक|किराएदार|किरायेदार|पड़ोसी|बिल्डर|ठेकेदार|दुकानदार"
_LENT = r"(?:udha+r|loan|karza?|qarz)"
_LENT_HI = r"(?:उधार|कर्ज|क़र्ज़|कर्ज़|लोन|ऋण)"
_FIRST_PERSON = r"(?=.*(?:\b(?:I|my|me|main|maine|mujhe|mujhse|mer[aei]|hum|hamar[aei])\b|मैं|मैंने|मुझे|मुझसे|मेर[ाेी]|हमें|हमार[ाेी]))"
_RESPONDENT_RE = [
    re.compile(rf"\bmer[aei]\s+(?:{_OPPONENT})\s+(?P<n>{_ROMAN_NAME})", re.IGNORECASE),
    re.compile(rf"(?P<n>{_ROMAN_NAME})\s+ke\s+khila+f\b", re.IGNORECASE),
    re.compile(rf"\b(?-i:{_NOT_A_PERSON})(?P<n>{_ROMAN_NAME})\s+ne\s+{_WHEN}(?:mujh(?:e|se|ko)|mer[aei]|hum(?:e|se|ein)|hamar[aei])\b{_NOT_AGAINST_ME}", re.IGNORECASE),
    re.compile(rf"(?P<n>{_FULL_NAME_HI})\s+(?:के\s+(?:खिलाफ|ख़िलाफ़|विरुद्ध)|ने\s+{_WHEN_HI}(?:मुझे|मुझसे|मुझको|मेर[ाेी]|हमें|हमसे|हमार[ाेी])){_NOT_AGAINST_ME_HI}"),
    re.compile(rf"मेर[ेाी]\s+(?:{_OPPONENT_HI})\s+(?P<n>{_HINDI_NAME})\s+(?:ने|को|से|के)(?!\S)"),
    re.compile(rf"(?P<n>{_HINDI_NAME})\s+के\s+(?:खिलाफ|ख़िलाफ़|विरुद्ध)"),
    re.compile(rf"\bmy\s+(?:former\s+|old\s+|ex-?\s?)?(?:{_ADVERSARY})\s*,?\s+(?:Mr\.?|Mrs\.?|Ms\.?|Shri|Smt\.?)?\s*(?-i:{_NOT_A_PERSON})(?P<n>{_ROMAN_NAME})", re.IGNORECASE),
    re.compile(rf"\A{_FIRST_PERSON}.*?\b(?:{_ADVERSARY})\s+(?-i:{_NOT_A_PERSON})(?P<n>{_ROMAN_NAME})\s+(?:ne|na|nahin?|ab|abhi|bhi)\b{_NOT_AGAINST_ME}", re.IGNORECASE | re.DOTALL),
    re.compile(rf"\A{_FIRST_PERSON}.*?(?:{_ADVERSARY_HI})\s+(?P<n>{_FULL_NAME_HI})\s+(?:ने|न|ना|नहीं|अब|भी)(?!\S){_NOT_AGAINST_ME_HI}", re.DOTALL),
    # "Maine 5 January 2025 ko Dinesh Yadav ko 1,50,000 rupaye udhaar diye": whoever lends complains about the borrower.
    re.compile(rf"\bmaine\s+{_WHEN}(?-i:{_NOT_A_PERSON})(?P<n>{_ROMAN_NAME})\s+ko\s+[^.\n]{{0,80}}?\b{_LENT}\b", re.IGNORECASE),
    re.compile(rf"मैंने\s+{_WHEN_HI}(?P<n>{_FULL_NAME_HI})\s+को\s+[^।\n]{{0,80}}?{_LENT_HI}"),
]


_ONLY_A_NAME_RE = re.compile(
    r"(?:\A|(?<=[.।!\n]))\s*(?:(?i:mera\s+naam|my\s+name\s+is|I\s+am|main)\s+(?:[A-Z][a-z]+\s*){1,3}(?i:hai|hoo?n|hun)?"
    r"|(?:मेरा\s+नाम|मैं)\s+(?:[\u0900-\u097F]+\s+){1,3}(?:है|हूँ|हूं))\s*[.।!]"
)


def without_introduction(text: str) -> str:
    """The story without "My name is Mohan Lal.": the AI gets the names separately and would make a fact of that sentence."""
    shorter = _ONLY_A_NAME_RE.sub("", text).strip() if any(named_parties(text)) else text
    return shorter or text


def named_parties(text: str) -> Tuple[Optional[str], Optional[str]]:
    """(petitioner, respondent) when the text says so in as many words, else None.

    "Ramesh ne Suresh ko paise diye" does not say who is complaining, so it yields nothing: a blank
    to confirm is better than a pleading with the parties swapped.
    """

    text = normalize(text)

    def first(patterns: List[re.Pattern]) -> Optional[str]:
        for pattern in patterns:
            match = pattern.search(text)
            if match:
                return match["n"].strip()
        return None

    return first(_PETITIONER_RE), first(_RESPONDENT_RE)


_WANTS_RE = re.compile(
    r"\b(?:I|we)\s+(?:want|need|seek|demand|request|would\s+like)\b(?!\s+(?:to\s+(?:know|ask|understand)|advice|help))|"
    r"\b(?:chahiye|chahie|chaiye|cha+ha?t(?:a|i|ee|e)\s+h|dilwa|dilaya\s+ja)|चाहिए|चाहिये|चाहता|चाहती|चाहते|दिलवा|दिलाया\s+जा",
    re.IGNORECASE,
)
_ASKS_RE = re.compile(r"\?|\b(?:kya|kaise|kab|kahan)\b|क्या|कैसे|कब|कहाँ", re.IGNORECASE)


def wanted(text: str) -> str:
    """What the user asks for, in their own words ("Mujhe paise wapas chahiye"), or ''."""
    sentences = re.split(r"(?<=[.।!?\n])(?<![Rr]s\.)(?<!RS\.)(?<!रु\.)(?<!M[rs]\.)(?<!Mrs\.)(?<!Dr\.)(?<!No\.)\s+", normalize(text))
    return " ".join(s.strip() for s in sentences if _WANTS_RE.search(s) and not _ASKS_RE.search(s))


# ── Names in another script ──────────────────────────────────────────────────

_CONSONANTS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह", (
    "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h").split()))  # fmt: skip
_VOWELS = dict(zip("अआइईउऊऋएऐओऔ", "a a i i u u ri e ai o au".split()))
_SIGNS = dict(zip("ािीुूृेैोौ", "a i i u u ri e ai o au".split()))
_NUKTA = {"ज": "z", "फ": "f", "ड": "d", "ढ": "dh", "क": "q", "ख": "kh", "ग": "g"}


_USUAL_SPELLING = {"सिंह": "Singh", "वर्मा": "Verma"}


def _romanize_word(word: str) -> str:
    if word in _USUAL_SPELLING:
        return _USUAL_SPELLING[word]
    syllables: List[Tuple[str, str]] = []  # (consonant, vowel)
    i = 0
    while i < len(word):
        char = word[i]
        following = word[i + 1] if i + 1 < len(word) else ""
        if char in _CONSONANTS:
            sound = _CONSONANTS[char]
            if following == "\u093c":  # nukta
                sound = _NUKTA.get(char, sound)
                i += 1
                following = word[i + 1] if i + 1 < len(word) else ""
            if following == "\u094d":  # halant: no vowel
                syllables.append((sound, ""))
                i += 1
            elif following in _SIGNS:
                syllables.append((sound, _SIGNS[following]))
                i += 1
            else:
                syllables.append((sound, "ə"))  # inherent vowel, dropped at the end of a word
        elif char in _VOWELS:
            syllables.append(("", _VOWELS[char]))
        elif char in "\u0902\u0901":
            syllables.append(("n", ""))
        i += 1
    # "राजेन्द्र" keeps its last vowel (Rajendra), "कुमार" does not.
    if len(syllables) > 1 and syllables[-1][1] == "ə" and syllables[-2][1]:
        syllables[-1] = (syllables[-1][0], "")
    return "".join(c + v for c, v in syllables).replace("ə", "a").capitalize()


def romanize_name(name: str) -> str:
    """'सुरेश शर्मा' -> 'Suresh Sharma', for an English draft. The spelling is a guess the user must confirm."""
    if not _DEVANAGARI_RE.search(name or ""):
        return name
    name = normalize(name)
    return " ".join(_romanize_word(word) if _DEVANAGARI_RE.search(word) else word for word in name.split())
