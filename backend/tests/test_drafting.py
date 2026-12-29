"""What the user enters must reach the draft, and what they did not enter must not be invented."""

import time
from unittest.mock import AsyncMock

import pytest
import spacy

from app.core.config import settings
from app.nlp import pipeline as pipeline_module
from app.models.case import Draft
from app.nlp.classifier import CaseClassifier
from app.nlp.fact_sheet import build_from_text
from app.nlp.generator import LegalDraftGenerator
from app.nlp.generator.config import CASE_TYPE_CONFIG
from app.nlp.generator.engine import EngineChoice
from app.nlp.ner import LegalNERExtractor
from app.nlp.pipeline import NLPPipeline, _claim_amount, _merge_statutes, _split_jurisdiction
from app.nlp.preprocessor import LegalTextPreprocessor
from app.nlp.relevance import is_legally_relevant
from app.schemas.case import CaseSubmit

CHEQUE_CASE = {
    "case_description": (
        "Suresh Sharma issued a cheque of Rs. 5,00,000 which was dishonoured for insufficient funds.\n\n"
        "Structured Particulars:\nComplainant Address: 12 MG Road, Saket\nPolice Station: Saket"
    ),
    "petitioner_name": "Ramesh Kumar",
    "respondent_name": "Suresh Sharma",
    "incident_date": "2024-03-15",
    "jurisdiction": "Saket District Court, New Delhi, Delhi",
    "sections_alleged": "Section 138 NI Act, Section 420 IPC",
    "relief_sought": "Compensation of twice the cheque amount",
}


@pytest.fixture
def nlp_pipeline():
    nlp = spacy.blank("en")
    nlp.add_pipe("sentencizer")
    pipeline = NLPPipeline()
    pipeline.nlp = nlp
    pipeline.preprocessor = LegalTextPreprocessor(nlp)
    pipeline.ner = LegalNERExtractor(nlp)
    pipeline.classifier = CaseClassifier()
    pipeline.generator = LegalDraftGenerator()
    pipeline._loaded = True
    return pipeline


async def test_form_input_reaches_the_draft(nlp_pipeline):
    sections = (await nlp_pipeline.process(CHEQUE_CASE))["draft"].sections

    title = sections["title_block"]
    assert "IN THE SAKET DISTRICT COURT AT NEW DELHI, DELHI" in title
    assert "U/S 138 NI Act, Section 420 IPC" in title
    body = sections["complaint_body"]
    assert "15 March 2024" in body
    assert "Ramesh Kumar, is residing at / having its office at 12 MG Road, Saket" in body
    assert "Police Station: Saket" in body
    assert "Section 138 NI Act, Section 420 IPC" in body
    assert "Compensation of twice the cheque amount" in sections["prayer"]


async def test_missing_facts_become_markers(nlp_pipeline):
    case = {"case_description": "The goods were never delivered although the full price had been paid in advance."}
    text = (await nlp_pipeline.process(case))["draft"].full_text

    for field in ("court name", "plaintiff's name", "defendant's name", "claim amount", "applicable sections"):
        assert f"[TO BE CONFIRMED: {field}]" in text
    for filler in ("AT CITY", "APPLICABLE LAW", "CLAIMED AMOUNT", "the relevant date"):
        assert filler not in text


async def test_relief_text_is_never_used_as_an_amount(nlp_pipeline):
    case = {
        **CHEQUE_CASE,
        "case_type": "Civil",
        "case_description": "XYZ Corp failed to deliver goods worth Rs. 50,00,000 as per the contract.",
        "relief_sought": "Recovery of the contract price with interest",
    }
    draft = (await nlp_pipeline.process(case))["draft"]
    assert "CIVIL SUIT FOR RECOVERY OF Rs. 50,00,000" in draft.sections["title_block"]
    # Damages are only claimed when the user asked for them.
    assert "DAMAGES" not in draft.sections["title_block"]
    assert "Rs. Recovery" not in draft.full_text
    assert "Rs. Rs." not in draft.full_text


@pytest.mark.parametrize("case_type", list(CASE_TYPE_CONFIG))
async def test_chosen_case_type_overrides_the_classifier(nlp_pipeline, case_type):
    # On its own this text classifies as Criminal.
    result = await nlp_pipeline.process({**CHEQUE_CASE, "case_type": case_type})
    assert result["classification"]["case_type"] == case_type
    assert CASE_TYPE_CONFIG[case_type]["p_label"] in result["draft"].sections["title_block"]


async def test_hindi_facts_are_not_erased(nlp_pipeline):
    facts = "रमेश कुमार ने सुरेश शर्मा को पांच लाख रुपये का चेक दिया जो बाउंस हो गया।"
    result = await nlp_pipeline.process({**CHEQUE_CASE, "case_description": facts})
    assert facts in result["draft"].sections["complaint_body"]


async def test_ai_words_the_facts_and_the_prayer_and_nothing_else(nlp_pipeline, monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "test-key")
    call = AsyncMock(side_effect=[
        "1. The Accused issued a cheque of Rs. 5,00,000 in favour of the Complainant.\n2. The said cheque was dishonoured.",
        "Direct the Accused to pay compensation of twice the cheque amount.",
    ])
    monkeypatch.setattr(nlp_pipeline.generator.engine.cloud, "call", call)

    draft = (await nlp_pipeline.process(CHEQUE_CASE))["draft"]

    assert call.await_count == 2
    assert "The said cheque was dishonoured." in draft.sections["complaint_body"]
    assert "Direct the Accused to pay compensation" in draft.sections["prayer"]
    source = f"groq:{settings.GROQ_MODEL}"
    assert draft.model_used == source
    assert draft.review_notes["written_by"] == source
    assert draft.review_notes["fallback_reason"] == ""
    assert draft.sources["affidavit"] == "template"
    system, user = (message["content"] for message in call.await_args_list[0].args[1])
    assert "Add nothing the client did not tell you: no other name, date, amount" in system
    assert "Suresh Sharma issued a cheque of Rs. 5,00,000" in user


async def test_editing_a_section_applies_the_users_note(nlp_pipeline, monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "test-key")
    call = AsyncMock(return_value="NEW PRAYER with interim compensation")
    monkeypatch.setattr(nlp_pipeline.generator.engine.cloud, "call", call)

    result = await nlp_pipeline.regenerate_section(
        "prayer", CHEQUE_CASE, {}, {"case_type": "Criminal"}, current_text="OLD PRAYER", instruction="Add interim compensation"
    )

    assert (result.text, result.instruction_applied) == ("NEW PRAYER with interim compensation", True)
    prompt = call.await_args.args[1][1]["content"]
    assert "OLD PRAYER" in prompt and "Add interim compensation" in prompt


async def test_editing_without_any_ai_keeps_the_section(nlp_pipeline):
    result = await nlp_pipeline.regenerate_section(
        "prayer", CHEQUE_CASE, {}, {"case_type": "Criminal"}, current_text="MY EDITED PRAYER", instruction="Make it shorter"
    )
    assert (result.text, result.instruction_applied) == ("MY EDITED PRAYER", False)


async def test_template_only_never_calls_the_cloud(nlp_pipeline, monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "test-key")
    call = AsyncMock()
    monkeypatch.setattr(nlp_pipeline.generator.engine.cloud, "call", call)
    draft = (await nlp_pipeline.process({**CHEQUE_CASE, "engine": EngineChoice("template")}))["draft"]
    call.assert_not_awaited()
    assert draft.model_used == "template"
    assert draft.review_notes["fallback_reason"] == "chosen"


@pytest.mark.parametrize("jurisdiction, expected", [
    ("Guntur District Court, Guntur, Andhra Pradesh", ("Guntur District Court", "Guntur, Andhra Pradesh")),
    ("Delhi High Court", ("Delhi High Court", "")),
    ("South Delhi, Delhi", ("", "South Delhi, Delhi")),
    (None, ("", "")),
])
def test_split_jurisdiction(jurisdiction, expected):
    assert _split_jurisdiction(jurisdiction) == expected


def test_merge_statutes_drops_only_what_is_already_covered():
    # "Section 13" is not covered by "Section 138".
    merged = _merge_statutes("Section 138 NI Act", ["Section 138", "Section 13", "IPC", "Section 420 IPC"])
    assert merged == ["Section 138 NI Act", "Section 420 IPC", "Section 13"]


@pytest.mark.parametrize("relief, facts, expected", [
    ("Refund", ["Rs 50 crore", "50 crore"], "Rs. 50 crore"),
    ("Refund", ["₹500000", "Rs. 5,00,000"], "Rs. 5,00,000"),
    ("Refund of Rs. 2,00,000", ["Rs. 5,00,000"], "Rs. 2,00,000"),
    ("Refund", ["Rs. 5,00,000", "Rs. 20,000"], ""),
    ("Refund", [], ""),
])
def test_claim_amount(relief, facts, expected):
    assert _claim_amount(relief, facts) == expected


def test_ner_keeps_order_of_appearance():
    ner = LegalNERExtractor(spacy.blank("en"))
    names = ["Zoya", "Amit", "Meera", "Bharat", "Kiran"]
    nlp = spacy.blank("en")
    ruler = nlp.add_pipe("entity_ruler")
    ruler.add_patterns([{"label": "PERSON", "pattern": name} for name in names])
    text = " and ".join(names + names)
    assert ner.extract(text, nlp(text))["persons"] == names


@pytest.mark.parametrize("prompt, is_legal", [
    ("How do I write a React component with different hooks?", False),
    ("What will the weather be like in Mumbai tomorrow evening?", False),
    ("Suresh ne 5 lakh ka cheque diya jo bounced ho gaya", True),
    ("My tenant has not paid rent for six months", True),
    ("My brother ignored our father's last wishes and the will he signed", True),
    ("मेरे मकान मालिक ने मुझे बिना सूचना के घर से निकाल दिया", True),
])
def test_legal_relevance(prompt, is_legal):
    assert is_legally_relevant(prompt) is is_legal


async def test_non_legal_prompt_gets_a_reply_instead_of_a_case(client):
    resp = await client.post(
        "/api/v1/cases/prompt", json={"prompt": "What is the best recipe for a chocolate cake with frosting?"}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["type"] == "non_legal"
    assert data["suggestions"]
    assert "programming" not in data["message"]
    assert (await client.get("/api/v1/cases/")).json() == []


async def test_prompt_creates_a_case_without_waiting_for_a_second_pipeline(client, monkeypatch):
    monkeypatch.setattr(pipeline_module, "NLPPipeline", None)  # building another one would fail loudly
    start = time.monotonic()
    resp = await client.post(
        "/api/v1/cases/prompt",
        json={"prompt": "tata steel failed to deliver goods, seeking damages for breach of contract"},
    )
    assert resp.status_code == 202
    assert time.monotonic() - start < 5
    # Nothing was recognised as a name: that is reported, not stored as "[Party 1]".
    assert "Petitioner/Complainant name" in resp.json()["missing_info"]


async def test_submitted_case_type_is_stored(client):
    payload = {"title": "ABC Ltd vs XYZ Corp", "case_type": "Property Dispute", "case_description": "Facts. " * 10}
    created = await client.post("/api/v1/cases/submit", json=payload)
    assert created.status_code == 202
    stored = await client.get(f"/api/v1/cases/{created.json()['id']}")
    assert stored.json()["case_type"] == "Property Dispute"

    bad = await client.post("/api/v1/cases/submit", json={**payload, "case_type": "Tax"})
    assert bad.status_code == 422


def test_schema_accepts_exactly_the_drafted_case_types():
    for case_type in CASE_TYPE_CONFIG:
        CaseSubmit(title="A vs B", case_type=case_type, case_description="x" * 40)


def test_placeholder_party_is_marked_missing():
    # create_case_from_prompt relies on this status to leave the name empty.
    assert build_from_text("goods were not delivered").parties[0].status == "MISSING"


def test_hindi_pdf_uses_a_font_that_has_hindi_letters():
    from app.utils.pdf_generator import generate_pdf_bytes

    pdf = generate_pdf_bytes("12345678-abc", "Civil", {"title_block": "रमेश कुमार   ...वादी", "complaint_body": "1. यह कि राशि देय है।"})
    assert pdf.startswith(b"%PDF") and b"NotoSerifDevanagari" in pdf
    assert b"NotoSerifDevanagari" not in generate_pdf_bytes("12345678-abc", "Civil", {"title_block": "Ramesh   ...Plaintiff"})


async def test_a_case_with_a_hindi_title_can_be_downloaded(client, db_session):
    payload = {"title": "रमेश कुमार vs सुरेश शर्मा", "case_type": "Civil", "case_description": "किराया वापस नहीं मिला। " * 5}
    case_id = (await client.post("/api/v1/cases/submit", json=payload)).json()["id"]
    db_session.add(Draft(case_id=case_id, sections={"title_block": "रमेश कुमार   ...वादी"}))
    await db_session.commit()
    download = await client.get(f"/api/v1/cases/{case_id}/export/pdf")
    assert download.status_code == 200
    assert "filename*=UTF-8''legal_draft_%E0%A4%B0" in download.headers["content-disposition"]


def test_a_monthly_salary_is_not_the_sum_in_dispute():
    assert _claim_amount("salary chahiye", ["Rs. 25,000"], "Salary Rs. 25,000 per month, 3 mahine se nahi mili") == ""
    assert _claim_amount("", [], "25000 mahina salary thi. 75000 rupaye baaki hain") == "Rs. 75,000"


def test_party_names_of_the_case_type_are_used():
    from app.nlp.generator.config import use_labels

    assert use_labels("प्रतिवादी ने वादी को मारा।", "Family Law", "hi") == "प्रत्यर्थी ने याचिकाकर्ता को मारा।"
    assert use_labels("the Defendant hit the Plaintiff", "Criminal", "en") == "the Accused hit the Complainant"
    assert use_labels("the Management of the company", "Civil", "en") == "the Management of the company"


async def test_a_hindi_date_is_written_in_english_in_an_english_draft(nlp_pipeline):
    case = {**CHEQUE_CASE, "incident_date": "10 जनवरी 2025", "case_description": "सुरेश शर्मा ने 10 जनवरी 2025 को मुझे धोखा दिया।"}
    draft = (await nlp_pipeline.process(case))["draft"]
    assert "10 January 2025" in draft.sections["complaint_body"]
    assert "जनवरी" not in draft.sections["affidavit"]


@pytest.mark.parametrize("section,text,language,relief,problem", [
    ("complaint_body", "That the Plaintiff lent Rs. 5,00,000 to the Defendant.", "en", "", None),
    ("complaint_body", "Our father died in 2024 and the Defendant gives me no share.", "en", "", "speaks as the client"),
    ("complaint_body", 'The Defendant told the Plaintiff: "I will not pay".', "en", "", None),
    ("complaint_body", "यह कि प्रतिवादी ने मेरे पैसे नहीं लौटाए।", "hi", "", "speaks as the client"),
    ("complaint_body", "The school refused the admission.", "en", "", "does not call the client Plaintiff"),
    ("prayer", "grant meri gratuity to the Plaintiff", "en", "meri gratuity", "contains Hindi words"),
    ("prayer", "direct the Defendant to return the deposit", "en", "deposit wapas chahiye", None),
    ("prayer", "return the deposit\npay Rs. 50,000 as damages", "en", "deposit wapas chahiye", "asks the court for more"),
    ("prayer", "return the deposit\npay Rs. 5,000 as damages", "en", "deposit aur 5,000 harjana", None),
    ("prayer", "return the deposit\nReturn the deposit.", "en", "deposit, harjana", "repeats itself"),
    ("prayer", "return the goods\ngrant the claim", "en", "saamaan wapas mile, yahi chahiye", "asks the court for more"),
    ("prayer", "direct the Defendant to return the goods", "en", "saamaan wapas mile aur usko saza ho", "to punish"),
    ("prayer", "return the goods\npunish the Defendant", "en", "saamaan wapas mile aur usko saza ho", None),
    ("prayer", "restrain the Defendant from deleting the post", "en", "post hatwao", "the opposite"),
    ("prayer", "hand over vacant possession of the plot", "en", "kabza hatwana hai", None),
    ("prayer", "return the goods\ngrant any other relief the Court deems fit", "en", "saamaan wapas mile", None),
    ("prayer", "वादी का सामान प्रतिवादी को लौटाया जाए।", "hi", "सामान वापस", "give something to प्रतिवादी"),
    ("prayer", "प्रतिवादी को वादी का सामान लौटाया जाए।", "hi", "सामान वापस", "give something to प्रतिवादी"),
    ("prayer", "प्रतिवादी को वादी का सामान लौटाने का आदेश दिया जाए।", "hi", "सामान वापस", None),
    ("prayer", "प्रतिवादी को दंड दिया जाए।", "hi", "उसे सजा हो", None),
])
def test_wording_a_pleading_cannot_have(section, text, language, relief, problem):
    from app.nlp.generator.generator import wording_problems

    problems = wording_problems(section, text, "Civil", language, relief)
    assert problems == [] if problem is None else any(problem in found for found in problems)


def test_every_request_is_named_to_the_model():
    from app.nlp.generator.generator import cloud_messages

    ctx = {"case_type": "Criminal", "language": "en", "relief_sought": "saamaan wapas mile aur usko saza ho"}
    assert "(1) saamaan wapas mile (2) usko saza ho" in cloud_messages("prayer", ctx, "Usne chain chura li.")[1]["content"]


def test_a_wish_in_the_first_person_is_quoted_in_the_template():
    from app.nlp.generator.template import TemplateGenerator

    ctx = {"case_type": "Civil", "language": "en", "description": "They dismissed me.", "relief_sought": "I want my job back."}
    assert 'in the Plaintiff\'s own words: "I want my job back."' in TemplateGenerator().generate_section("prayer", ctx)
    ctx = {"case_type": "Civil", "language": "hi", "description": "मोहन लाल ने मेरा डिपॉज़िट नहीं लौटाया।", "relief_sought": "मुझे डिपॉज़िट वापस चाहिए।"}
    assert 'अपने शब्दों में इस प्रकार हैं: "मोहन लाल ने मेरा' in TemplateGenerator().generate_section("complaint_body", ctx)
    assert '"मुझे डिपॉज़िट वापस चाहिए।"' in TemplateGenerator().generate_section("prayer", ctx)
