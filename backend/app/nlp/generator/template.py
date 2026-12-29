"""The fixed legal format of every section, in English and Hindi.

This is both the last engine of the chain (it needs no AI) and the frame around AI-written text.
It states only what the user supplied; everything else becomes a [TO BE CONFIRMED: ...] marker.
"""

import re
from datetime import datetime
from typing import Dict, List, Optional, Sequence, Tuple

from app.nlp.fact_sheet import missing_marker
from app.nlp.generator.config import (
    DEFAULT_CASE_TYPE,
    NO_AMOUNT_CASE_TYPES,
    SECTION_ORDER,
    DraftLanguage,
    labels,
)
from app.nlp.language import in_own_words, with_gloss

# The case form appends its extra fields to the narrative under this heading.
PARTICULARS_HEADING = "Structured Particulars:"

# Names of missing facts, in Hindi drafts.
_HINDI_FIELDS = {
    "court name": "न्यायालय का नाम",
    "applicable sections": "लागू धाराएँ",
    "claim amount": "दावे की राशि",
    "property valuation": "संपत्ति का मूल्यांकन",
    "relief sought": "माँगा गया अनुतोष",
    "incident date": "घटना की तिथि",
    "date of cause of action": "वाद कारण की तिथि",
    "place of cause of action": "वाद कारण का स्थान",
    "names of other witnesses, if any": "अन्य साक्षियों के नाम, यदि हों",
    "other documents relied upon, if any": "अन्य दस्तावेज़, यदि हों",
}

# What the user mentioned -> the document that shows it. Nothing is listed that was not mentioned.
_DOCUMENTS: List[Tuple[str, str, str]] = [
    (r"\bcheque", "Original cheque", "मूल चेक"),
    (r"\bbounce|\bdishono", "Return memo for the dishonoured cheque", "चेक अनादरण का रिटर्न मेमो"),
    (r"\bnotices?\b", "Copy of the notice referred to in the facts, with proof of service", "तथ्यों में उल्लिखित नोटिस की प्रति एवं तामील का प्रमाण"),
    (r"\bagreement\b|\bcontract\b|\bdeed\b", "The agreement / contract referred to in the facts", "तथ्यों में उल्लिखित अनुबंध / करार"),
    (r"\blease\b|\brent\b|\btenan|\blandlord\b", "Documents showing the tenancy", "किरायेदारी दर्शाने वाले दस्तावेज़"),
    (r"\bsalary\b|\bwages\b", "Record of the salary / wages claimed", "दावा किए गए वेतन का अभिलेख"),
    (r"\btermination\b|\bterminated\b|\bdismiss", "Order or message ending the employment", "सेवा समाप्ति का आदेश या संदेश"),
    (r"\bbank\b|\bupi\b|\bneft\b|\brtgs\b", "Bank record of the transaction referred to in the facts", "तथ्यों में उल्लिखित लेन-देन का बैंक अभिलेख"),
    (r"\binvoices?\b|\breceipts?\b|\bbills?\b", "The bills / receipts referred to in the facts", "तथ्यों में उल्लिखित बिल / रसीदें"),
    (r"\bf\.?i\.?r\b", "Copy of the FIR", "प्राथमिकी (एफ.आई.आर.) की प्रति"),
    (r"\bhospital|\bmedical|\binjur", "Medical record", "चिकित्सा अभिलेख"),
    (r"\bmarriage\b|\bmarried\b|\bhusband\b|\bwife\b|\bdivorce\b", "Proof of marriage", "विवाह का प्रमाण"),
    (r"\bland\b|\bhouse property\b|\bplot\b|\bpossession\b", "Title / revenue record of the property", "संपत्ति का स्वामित्व / राजस्व अभिलेख"),
    (r"\bwhats ?app\b|\be-?mails?\b|\bmessages?\b|\bsms\b", "Copies of the messages referred to in the facts", "तथ्यों में उल्लिखित संदेशों की प्रतियाँ"),
    (r"\bphotos?\b|\bphotographs?\b|\bvideos?\b", "The photographs / videos referred to in the facts", "तथ्यों में उल्लिखित फ़ोटो / वीडियो"),
]  # fmt: skip
_DOCUMENTS_RE = [(re.compile(pattern, re.IGNORECASE), en, hi) for pattern, en, hi in _DOCUMENTS]


def _marker(field: str, language: DraftLanguage) -> str:
    return missing_marker(_HINDI_FIELDS.get(field, field) if language == "hi" else field)


def _format_date(value: str) -> str:
    """'2024-03-15' (what the form's date picker sends) -> '15 March 2024'. Anything else is kept as written."""
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%d %B %Y").lstrip("0")
    except ValueError:
        return value


def split_particulars(description: str) -> Tuple[str, Dict[str, str]]:
    """Separate the narrative from the 'Label: value' lines the case form appends to it."""
    facts, _, block = description.partition(PARTICULARS_HEADING)
    particulars: Dict[str, str] = {}
    label = ""
    for line in block.splitlines():
        head, sep, value = line.partition(":")
        if sep and value.strip():
            label = head.strip()
            particulars[label] = value.strip()
        elif label and line.strip():
            particulars[label] += f" {line.strip()}"  # a multi-line value
    return " ".join(facts.split()), particulars


def _numbered(items: Sequence[str]) -> str:
    return "\n".join(f"{number}. {item}" for number, item in enumerate(items, 1))


class TemplateGenerator:
    """Fills the fixed format from the context built by NLPPipeline._build_generation_context."""

    def generate_section(
        self, section: str, context: Dict, ai_paragraphs: Optional[List[str]] = None
    ) -> str:
        """One section. `ai_paragraphs` replaces the facts (complaint_body) or the reliefs (prayer)."""
        case = _Case(context)
        if section == "title_block":
            return case.title_block()
        if section == "complaint_body":
            return case.complaint_body(ai_paragraphs)
        if section == "prayer":
            return case.prayer(ai_paragraphs)
        if section == "list_of_witnesses":
            return case.witnesses()
        if section == "list_of_documents":
            return case.documents()
        if section == "affidavit":
            return case.affidavit()
        if section == "evidence_affidavit":
            return case.evidence_affidavit()
        raise ValueError(f"Unknown section: {section}")

    def generate_all_sections(self, context: Dict) -> Dict[str, str]:
        return {section: self.generate_section(section, context) for section in SECTION_ORDER}


class _Case:
    """One case's facts plus the wording of its language."""

    def __init__(self, context: Dict) -> None:
        self.language: DraftLanguage = "hi" if context.get("language") == "hi" else "en"
        self.hi = self.language == "hi"
        self.case_type = context.get("case_type") or DEFAULT_CASE_TYPE
        words = labels(self.case_type, self.language)
        self.p_label, self.r_label = words["p_label"], words["r_label"]
        self.case_no_label, self.jurisdiction = words["case_no_label"], words["jurisdiction"]

        p_name = "का नाम" if self.hi else "'s name"
        self.p = context.get("petitioner_name") or missing_marker(f"{self._lower(self.p_label)}{self._gap()}{p_name}")
        self.r = context.get("respondent_name") or missing_marker(f"{self._lower(self.r_label)}{self._gap()}{p_name}")
        self.incident = _format_date(context.get("incident_date") or "")
        self.amount = context.get("amount") or ""
        self.statutes = ", ".join(context.get("statutes") or [])[:500].strip()
        # Codes of procedure say how a case is heard, not what the other side did wrong.
        broken = [law for law in re.split(r",\s+(?=Section|Article|धारा)", self.statutes) if not re.search(r"\b(?:CrPC|BNSS|CPC)\b", law)]
        self.laws_broken = ", ".join(broken)
        self.relief = (context.get("relief_sought") or "").strip()
        self.court = context.get("court") or ""
        self.place = context.get("location") or ""
        self.facts, self.particulars = split_particulars(context.get("description") or "")
        # Everything the user said, readable by the English patterns below.
        self.said = with_gloss("\n".join([self.facts, *self.particulars.values(), self.relief, self.statutes])).lower()

    def _lower(self, label: str) -> str:
        return label if self.hi else label.lower()

    def _gap(self) -> str:
        return " " if self.hi else ""

    def _missing(self, field: str) -> str:
        return _marker(field, self.language)

    def _mentioned(self, pattern: str) -> bool:
        return bool(re.search(pattern, self.said))

    # ── Sections ─────────────────────────────────────────────────────────────
    def title_block(self) -> str:
        if self.hi:
            heading = f"न्यायालय {self.court}" if self.court else f"न्यायालय {self._missing('court name')}"
            place = f", {self.place}" if self.place else ""
            versus = "बनाम"
        else:
            heading = f"IN THE {self.court.upper()}" if self.court else f"IN THE COURT OF {self._missing('court name')}"
            place = f" AT {self.place.upper()}" if self.place else ""
            versus = "VERSUS"
        return (
            f"{heading}{place}\n{self.case_no_label}  ____/ ____\n\n"
            f"{self.p}   ...{self.p_label}\n{versus}\n{self.r}   ...{self.r_label}\n\n{self.doc_title()}"
        )

    def doc_title(self) -> str:
        """Title of the pleading. The affidavits quote it, so every section must build it the same way.

        It names a relief only when the user asked for it or described it.
        """
        # The titles already say "U/S", so drop a leading "Section" ("U/S 138 NI Act").
        statutes = re.sub(r"^(?:sections?|sec\.|s\.|धारा)\s*", "", self.statutes, flags=re.IGNORECASE)
        statutes = statutes or self._missing("applicable sections")
        damages = self._mentioned(r"\bdamages?\b|\bcompensation\b")
        title_en, title_hi = self._title_words(damages)
        if self.hi:
            return f"{title_hi} (अंतर्गत {statutes})"
        # "U/S 138 NI Act", but "UNDER Consumer Protection Act 2019": an Act alone is no section.
        joiner = "UNDER" if self.case_type == "Constitutional" or re.match(r"[A-Z].*\bAct\b", statutes) else "U/S"
        return f"{title_en} {joiner} {statutes}"

    def _title_words(self, damages: bool) -> Tuple[str, str]:
        if self.case_type == "Criminal":
            return "COMPLAINT ON BEHALF OF THE COMPLAINANT", "परिवादी की ओर से परिवाद"
        if self.case_type == "Family Law":
            if self._mentioned(r"\bdivorce\b"):
                return "PETITION FOR DIVORCE", "विवाह-विच्छेद हेतु याचिका"
            if self._mentioned(r"\bmaintenance\b"):
                return "PETITION FOR MAINTENANCE", "भरण-पोषण हेतु याचिका"
            if self._mentioned(r"\bcustody\b"):
                return "PETITION FOR CUSTODY", "अभिरक्षा हेतु याचिका"
            return "PETITION", "याचिका"
        if self.case_type == "Labour / Employment":
            if self._mentioned(r"\bterminat|\bdismiss|\breinstat|\bremoved from (?:service|job)"):
                return "PETITION FOR REINSTATEMENT AND BACK WAGES", "पुनर्नियुक्ति एवं बकाया वेतन हेतु याचिका"
            if self._mentioned(r"\bwages?\b|\bsalary\b"):
                return "PETITION FOR RECOVERY OF WAGES", "वेतन की वसूली हेतु याचिका"
            return "PETITION", "याचिका"
        if self.case_type == "Constitutional":
            return "WRIT PETITION", "रिट याचिका"
        if self.case_type == "Property Dispute":
            if self._mentioned(r"\bpartition\b"):
                return "SUIT FOR PARTITION", "बँटवारे हेतु वाद"
            reliefs = []
            if self._mentioned(r"\bpossession\b|\bencroach|\bevict|\boccup"):
                reliefs.append(("POSSESSION", "कब्ज़ा"))
            if self._mentioned(r"\binjunction\b|\brestrain"):
                reliefs.append(("PERMANENT INJUNCTION", "स्थायी निषेधाज्ञा"))
            if reliefs:
                return (
                    "SUIT FOR " + " AND ".join(en for en, _ in reliefs),
                    " एवं ".join(hi for _, hi in reliefs) + " हेतु वाद",
                )
            return "SUIT RELATING TO IMMOVABLE PROPERTY", "अचल संपत्ति संबंधी वाद"
        # Civil
        if self.amount:
            return (
                f"CIVIL SUIT FOR RECOVERY OF {self.amount}" + (" AND DAMAGES" if damages else ""),
                f"{self.amount} की वसूली" + (" एवं हर्जाने" if damages else "") + " हेतु सिविल वाद",
            )
        return "CIVIL SUIT" + (" FOR DAMAGES" if damages else ""), ("हर्जाने हेतु " if damages else "") + "सिविल वाद"

    def facts_paragraphs(self) -> List[str]:
        """The facts without AI: the user's own words, marked as such when they are in another language or say "I"."""
        can_state = not in_own_words(self.facts, self.language)
        if self.hi:
            if can_state:
                return [f"यह कि दिनांक {self.incident} को निम्नलिखित घटनाएँ हुईं: {self.facts}" if self.incident
                        else f"यह कि प्रकरण के तथ्य इस प्रकार हैं: {self.facts}"]  # fmt: skip
            when = f"यह कि घटना दिनांक {self.incident} की है। " if self.incident else "यह कि "
            return [f"{when}प्रकरण के तथ्य {self.p_label} के अपने शब्दों में इस प्रकार हैं: \"{self.facts}\""]
        if can_state:
            return [f"That on or about {self.incident}, the following events took place: {self.facts}" if self.incident
                    else f"That the facts of the case are as follows: {self.facts}"]  # fmt: skip
        when = f"That the events took place on or about {self.incident}. The" if self.incident else "That the"
        return [f"{when} facts of the case, in the {self.p_label}'s own words, are as follows: \"{self.facts}\""]

    def complaint_body(self, facts: Optional[List[str]] = None) -> str:
        particulars = dict(self.particulars)
        # The form's labels are always English, whatever language the draft is in.
        english = labels(self.case_type, "en")
        p_address = particulars.pop(f"{english['p_label']} Address", "")
        r_address = particulars.pop(f"{english['r_label']} Address", "")
        paras: List[str] = []
        cause_date = self.incident or self._missing("date of cause of action")
        cause_place = self.place or self._missing("place of cause of action")

        if self.hi:
            p_address = p_address or missing_marker(f"{self.p_label} का पता")
            r_address = r_address or missing_marker(f"{self.r_label} का पता")
            paras.append(f"यह कि {self.p_label} {self.p} का निवास / कार्यालय {p_address} पर है तथा {self.r_label} {self.r} का निवास / कार्यालय {r_address} पर है।")
            paras += facts or self.facts_paragraphs()
            if particulars:
                paras.append("यह कि आवश्यक विवरण इस प्रकार हैं: " + "; ".join(f"{k}: {v}" for k, v in particulars.items()) + "।")
            if self.amount and self.case_type not in NO_AMOUNT_CASE_TYPES:
                paras.append(f"यह कि इस विवाद में अंतर्निहित राशि {self.amount} है।")
            if self.laws_broken:
                paras.append(f"यह कि {self.r_label} के उपर्युक्त कृत्य एवं चूक {self.laws_broken} के उपबंधों को आकर्षित करते हैं।")
            paras.append(f"यह कि वाद कारण दिनांक {cause_date} को {cause_place} में उत्पन्न हुआ तथा इस माननीय न्यायालय को {self.jurisdiction} प्राप्त है।")
            if self.valuation():
                paras.append(f"यह कि न्यायालय शुल्क एवं अधिकारिता के प्रयोजन हेतु वाद का मूल्यांकन {self.valuation()} है।")
            if self.case_type == "Criminal":
                paras.append(f"यह कि {self.r_label} उपर्युक्त अपराधों के लिए विधि अनुसार कार्यवाही का भागी है।")
            return _numbered(paras)

        p_address = p_address or missing_marker(f"{self.p_label.lower()}'s address")
        r_address = r_address or missing_marker(f"{self.r_label.lower()}'s address")
        paras.append(
            f"That the {self.p_label}, {self.p}, is residing at / having its office at {p_address}, "
            f"and the {self.r_label}, {self.r}, is residing at / having its office at {r_address}."
        )
        paras += facts or self.facts_paragraphs()
        if particulars:
            paras.append("That the relevant particulars are as under: " + "; ".join(f"{k}: {v}" for k, v in particulars.items()) + ".")
        if self.amount and self.case_type not in NO_AMOUNT_CASE_TYPES:
            paras.append(f"That the amount involved in the present dispute is {self.amount}.")
        if self.laws_broken:
            paras.append(f"That the acts and omissions of the {self.r_label} attract the provisions of {self.laws_broken}.")
        paras.append(f"That the cause of action arose on {cause_date} at {cause_place}, and this Hon'ble Court has {self.jurisdiction}.")
        if self.valuation():
            paras.append(f"That the valuation of the suit for the purpose of court fees and jurisdiction is {self.valuation()}.")
        if self.case_type == "Criminal":
            paras.append(f"That the {self.r_label} is liable to be proceeded against for the aforesaid offences.")
        return _numbered(paras)

    def valuation(self) -> str:
        if self.case_type == "Civil":
            return self.amount or self._missing("claim amount")
        if self.case_type == "Property Dispute":
            # An amount in the facts may be rent or an advance, so it is never assumed to be the property's value.
            return self._missing("property valuation")
        return ""

    def prayer(self, reliefs: Optional[List[str]] = None) -> str:
        items = [r.strip().rstrip(".;।") for r in reliefs or [] if r.strip()]
        if self.hi:
            if self.relief and in_own_words(self.relief, "hi"):
                items = items or [f"{self.p_label} के अपने शब्दों में माँगा गया अनुतोष प्रदान किया जाए: \"{self.relief}\""]
            items = items or [f"निम्नलिखित अनुतोष प्रदान किया जाए: {self.relief.rstrip('.।') or self._missing('relief sought')}"]
            items += [f"{self.r_label} से {self.p_label} को इस कार्यवाही का व्यय दिलाया जाए", "न्यायहित में जो अन्य आदेश यह माननीय न्यायालय उचित समझे, पारित किया जाए"]
            opening = "अतः सविनय प्रार्थना है कि यह माननीय न्यायालय कृपा कर:"
            closing = f"इस कृपा के लिए {self.p_label} सदैव आभारी रहेगा।"
            end = "।"
        else:
            if self.relief and in_own_words(self.relief, "en"):
                items = items or [f"grant the relief sought, in the {self.p_label}'s own words: \"{self.relief}\""]
            items = items or [f"grant the following relief: {self.relief.rstrip('.') or self._missing('relief sought')}"]
            items += [
                f"award costs of this proceeding in favour of the {self.p_label} and against the {self.r_label}",
                "pass such other and further order(s) as this Hon'ble Court may deem fit and proper in the interest of justice",
            ]
            opening = "WHEREFORE, it is most respectfully prayed that this Hon'ble Court may be pleased to:"
            closing = f"AND FOR THIS ACT OF KINDNESS, THE {self.p_label.upper()} SHALL EVER PRAY."
            end = "."
        lines = [f"({chr(97 + i)}) {item}{end if i == len(items) - 1 else ';'}" for i, item in enumerate(items[:26])]
        return f"{opening}\n" + "\n".join(lines) + f"\n\n{closing}"

    def witnesses(self) -> str:
        return _numbered([f"{self.p} ({self.p_label})", self._missing("names of other witnesses, if any")])

    def documents(self) -> str:
        identity = f"{self.p_label} का पहचान पत्र" if self.hi else f"Identity proof of the {self.p_label}"
        listed = [hi if self.hi else en for pattern, en, hi in _DOCUMENTS_RE if pattern.search(self.said)]
        return _numbered([identity, *listed, self._missing("other documents relied upon, if any")])

    def affidavit(self) -> str:
        title = self.doc_title()
        incident = self.incident or self._missing("incident date")
        amount = self.amount or self._missing("claim amount")
        if self.hi:
            statements = [
                f"यह कि मैं उपर्युक्त प्रकरण में {self.p_label} हूँ तथा प्रकरण के तथ्यों एवं परिस्थितियों से भली-भाँति परिचित हूँ।",
                f"यह कि संलग्न {title} की विषय-वस्तु मेरी जानकारी एवं विश्वास के अनुसार सत्य एवं सही है।",
                f"यह कि घटना दिनांक {incident} की है।",
            ]
            if self.case_type not in NO_AMOUNT_CASE_TYPES:
                statements.append(f"यह कि अंतर्निहित राशि {amount} है।")
            statements.append("यह कि मैंने कोई भी सारवान तथ्य नहीं छिपाया है।")
            return (
                f"मैं, {self.p}, {self.p_label}, शपथपूर्वक निम्नलिखित कथन करता/करती हूँ:\n\n" + "\n\n".join(_numbered(statements).split("\n"))
                + "\n\nसत्यापन:\n\nआज दिनांक ____ माह ______ 20__ को ______ में सत्यापित किया गया कि उपर्युक्त शपथ-पत्र की विषय-वस्तु "
                f"मेरी जानकारी एवं विश्वास के अनुसार सत्य है तथा कोई सारवान तथ्य छिपाया नहीं गया है।\n\nशपथकर्ता\n{self.p}"
            )  # fmt: skip
        statements = [
            f"That I am the {self.p_label.lower()} in the above matter and am fully conversant with the facts and circumstances of the case.",
            f"That the contents of the accompanying {title} are true and correct to my knowledge and belief.",
            f"That the incident occurred on or about {incident}.",
        ]
        if self.case_type not in NO_AMOUNT_CASE_TYPES:
            statements.append(f"That the amount involved is {amount}.")
        statements.append("That I have not suppressed any material fact.")
        return (
            f"I, {self.p}, the {self.p_label.lower()} herein, do hereby solemnly affirm and declare as under:\n\n"
            + "\n\n".join(_numbered(statements).split("\n"))
            + "\n\nVERIFICATION:\n\n"
            "Verified at ______ on this ____ day of ______, 20__, that the contents of the above affidavit "
            "are true and correct to my knowledge and belief and nothing material has been concealed therefrom.\n\n"
            f"DEPONENT\n{self.p}"
        )

    def evidence_affidavit(self) -> str:
        title = self.doc_title()
        if self.hi:
            return (
                f"शपथ-पत्र द्वारा साक्ष्य\n\nमैं, {self.p}, {self.p_label}, शपथपूर्वक कथन करता/करती हूँ:\n\n"
                f"1. {title} में वर्णित तथ्य सत्य एवं सही हैं।\n"
                "2. इसके साथ प्रस्तुत दस्तावेज़ वास्तविक एवं प्रामाणिक हैं।\n"
                f"3. साक्ष्य संलग्न दस्तावेज़ों की सूची के अनुसार है।\n\nशपथकर्ता\n{self.p}"
            )
        return (
            f"EVIDENCE BY WAY OF AFFIDAVIT\n\n"
            f"I, {self.p}, the {self.p_label.lower()} herein, do hereby state on solemn affirmation:\n\n"
            f"1. The facts stated in the {title} are true and correct.\n"
            f"2. The documents filed along with it are genuine and authentic.\n"
            f"3. The evidence relied upon is as per the list of documents filed.\n\n"
            f"DEPONENT\n{self.p}"
        )
