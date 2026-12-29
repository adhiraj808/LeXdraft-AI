"""Generator configuration: section order and per-case-type wording in both draft languages."""

import re
from typing import Any, Dict, List, Literal

DraftLanguage = Literal["en", "hi"]

# Order in which the 7 sections are generated, stored and exported.
SECTION_ORDER: List[str] = [
    "title_block",
    "complaint_body",
    "prayer",
    "list_of_witnesses",
    "list_of_documents",
    "affidavit",
    "evidence_affidavit",
]

# Only these are worded by an AI model. The others follow a fixed legal format, and letting a model
# write them is how banks, notices and witnesses nobody mentioned got into drafts.
AI_SECTIONS = ("complaint_body", "prayer")

CASE_TYPE_CONFIG: Dict[str, Dict[str, Any]] = {
    "Criminal": {
        "p_label": "Complainant",
        "r_label": "Accused",
        "case_no_label": "C.C. NO.",
        "jurisdiction": "jurisdiction to take cognizance of the offence under Section 210 BNSS (earlier Section 190 CrPC)",
        "hi": {
            "p_label": "परिवादी",
            "r_label": "अभियुक्त",
            "case_no_label": "परिवाद संख्या",
            "jurisdiction": "धारा 210 बी.एन.एस.एस. (पूर्व में धारा 190 दं.प्र.सं.) के अंतर्गत अपराध का संज्ञान लेने की अधिकारिता",
        },
    },
    "Civil": {
        "p_label": "Plaintiff",
        "r_label": "Defendant",
        "case_no_label": "C.S. NO.",
        "jurisdiction": "pecuniary and territorial jurisdiction under Sections 15 to 20 CPC",
        "hi": {
            "p_label": "वादी",
            "r_label": "प्रतिवादी",
            "case_no_label": "वाद संख्या",
            "jurisdiction": "धारा 15 से 20 सी.पी.सी. के अंतर्गत आर्थिक एवं क्षेत्रीय अधिकारिता",
        },
    },
    "Family Law": {
        "p_label": "Petitioner",
        "r_label": "Respondent",
        "case_no_label": "PETITION NO.",
        "jurisdiction": "jurisdiction to entertain and decide the present petition",
        "hi": {
            "p_label": "याचिकाकर्ता",
            "r_label": "प्रत्यर्थी",
            "case_no_label": "याचिका संख्या",
            "jurisdiction": "इस याचिका को सुनने एवं निर्णीत करने की अधिकारिता",
        },
    },
    "Labour / Employment": {
        "p_label": "Workman",
        "r_label": "Management",
        "case_no_label": "I.D. CASE NO.",
        "jurisdiction": "jurisdiction to adjudicate the present dispute under the labour laws in force",
        "hi": {
            "p_label": "कर्मकार",
            "r_label": "प्रबंधन",
            "case_no_label": "औद्योगिक विवाद संख्या",
            "jurisdiction": "प्रचलित श्रम विधियों के अंतर्गत इस विवाद के न्यायनिर्णयन की अधिकारिता",
        },
    },
    "Constitutional": {
        "p_label": "Petitioner",
        "r_label": "Respondent",
        "case_no_label": "W.P. NO.",
        "jurisdiction": "jurisdiction under Article 226 / Article 32 of the Constitution of India",
        "hi": {
            "p_label": "याचिकाकर्ता",
            "r_label": "प्रत्यर्थी",
            "case_no_label": "रिट याचिका संख्या",
            "jurisdiction": "भारत के संविधान के अनुच्छेद 226 / अनुच्छेद 32 के अंतर्गत अधिकारिता",
        },
    },
    "Property Dispute": {
        "p_label": "Plaintiff",
        "r_label": "Defendant",
        "case_no_label": "C.S. NO.",
        "jurisdiction": "territorial jurisdiction under Section 16 CPC, the property being situated within its limits",
        "hi": {
            "p_label": "वादी",
            "r_label": "प्रतिवादी",
            "case_no_label": "वाद संख्या",
            "jurisdiction": "धारा 16 सी.पी.सी. के अंतर्गत क्षेत्रीय अधिकारिता, क्योंकि संपत्ति इसकी सीमा में स्थित है,",
        },
    },
}

DEFAULT_CASE_TYPE = "Civil"

# Case types whose pleadings do not state a claim amount.
NO_AMOUNT_CASE_TYPES = ("Family Law", "Criminal", "Constitutional")


def use_labels(text: str, case_type: str, language: DraftLanguage) -> str:
    """Models sometimes call a Respondent "the Defendant": put this case type's own party names in."""
    own = labels(case_type, language)
    for key in ("p_label", "r_label"):
        # "Management" and "Workman" are ordinary words outside a labour case.
        others = {labels(other, language)[key] for other in CASE_TYPE_CONFIG if other != "Labour / Employment"}
        others -= {own["p_label"], own["r_label"]}
        for other in others:
            text = re.sub(rf"(?<![\w\u0900-\u097F]){re.escape(other)}(?![\w\u0900-\u097F])", own[key], text)
    return text


def labels(case_type: str, language: DraftLanguage) -> Dict[str, str]:
    """Party labels, case number prefix and jurisdiction clause in the draft's language."""
    config = CASE_TYPE_CONFIG.get(case_type, CASE_TYPE_CONFIG[DEFAULT_CASE_TYPE])
    return config["hi"] if language == "hi" else {k: v for k, v in config.items() if k != "hi"}
