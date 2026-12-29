"""Hindi and Hinglish input, and the rule that a draft contains only what the user said."""

import pytest

from app.nlp.classifier import CaseClassifier
from app.nlp.grounding import find_unsupported
from app.nlp.language import (
    amounts_in,
    dates_in,
    detect_language,
    format_inr,
    monthly_amounts,
    named_parties,
    romanize_name,
    wanted,
    with_gloss,
    with_hindi_months,
)
from app.nlp.relevance import is_legally_relevant

HINGLISH = "Suresh Sharma ne mujhe 5 lakh ka cheque diya tha jo 15 March 2024 ko bounce ho gaya"
HINDI = "सुरेश शर्मा ने मुझे ५ लाख रुपये का चेक दिया था जो 15 मार्च 2024 को बाउंस हो गया"
ENGLISH = "Suresh Sharma gave me a cheque of Rs. 5,00,000 which was dishonoured on 15 March 2024"


@pytest.mark.parametrize("text, language", [
    (ENGLISH, "en"),
    (HINGLISH, "hinglish"),
    (HINDI, "hi"),
    ("Mera landlord deposit wapas nahi kar raha", "hinglish"),
    ("The tenant has not paid rent for six months", "en"),
])
def test_detect_language(text, language):
    assert detect_language(text) == language


@pytest.mark.parametrize("text", [ENGLISH, HINGLISH, HINDI])
def test_the_same_facts_are_read_in_every_language(text):
    assert amounts_in(text) == [500000]
    assert dates_in(text) == [(2024, 3, 15)]
    assert is_legally_relevant(text)


@pytest.mark.parametrize("source", [ENGLISH, HINGLISH, HINDI])
def test_a_faithful_text_passes(source):
    text = "The Accused issued a cheque of Rs. 5,00,000 in favour of the Complainant, which was dishonoured on 15 March 2024."
    assert find_unsupported(text, source) == []


@pytest.mark.parametrize("added, reported", [
    ("The Complainant sent a legal notice.", "a legal notice"),
    ("The loan carried interest at 18% per annum.", "the rate 18%"),
    ("An amount of Rs. 50,000 was spent on litigation.", "the amount Rs. 50,000"),
    ("This happened on 2 April 2024.", "the date 2/4/2024"),
    ("The Accused is liable under Section 420.", "section 420"),
    ("Reliance is placed on Dashrath v. State.", "the case citation 'Dashrath v. State'"),
])
def test_an_invention_is_reported(added, reported):
    assert reported in find_unsupported(added, HINGLISH)


@pytest.mark.parametrize("source", [
    "Ramesh ne mujhse 2 lakh udhaar liye aur wapas nahi kiye",
    "Ramesh borrowed 2 lakh rupees from me in cash and did not repay",
    "रमेश ने मुझसे 2 लाख रुपये उधार लिए और वापस नहीं किए",
])
def test_a_bank_the_user_never_mentioned_is_reported(source):
    text = "The Defendant borrowed Rs. 2,00,000, which was transferred through the bank."
    assert find_unsupported(text, source) == ["a bank"]


@pytest.mark.parametrize("source", [
    "3 mahine se salary nahi mili, 25000 mahina hai",
    "तीन महीने से वेतन नहीं मिला, वेतन 25000 रुपये प्रति माह है",
    "I was not paid for three months. My salary is Rs. 25,000 per month.",
])
def test_unpaid_months_may_be_added_up(source):
    assert find_unsupported("The Workman is owed a salary of Rs. 75,000.", source) == []
    assert find_unsupported("The Workman is owed a salary of Rs. 1,00,000.", source) == ["the amount Rs. 1,00,000"]


@pytest.mark.parametrize("source", ["Usne ghar se sone ki chain chura li", "उसने घर से सोने की चेन चुरा ली", "He stole my gold chain"])
def test_a_theft_told_with_the_verb_is_a_theft(source):
    assert find_unsupported("The Accused committed theft of a gold chain.", source) == []


@pytest.mark.parametrize("text,petitioner,respondent", [
    ("Suresh Sharma ne mujhse 5 lakh udhaar liye, wapas nahi kar raha. Main Ramesh Kumar hoon, Jaipur se.", "Ramesh Kumar", "Suresh Sharma"),
    ("Suresh Sharma borrowed 5 lakh from me. I am Ramesh Kumar from Jaipur.", "Ramesh Kumar", None),
    ("सुरेश शर्मा ने मुझे ५ लाख का चेक दिया जो बाउंस हो गया", None, "सुरेश शर्मा"),
    ("कल सुरेश कुमार शर्मा ने मुझसे पैसे लिए। मैं रमेश वर्मा हूँ।", "रमेश वर्मा", "सुरेश कुमार शर्मा"),
    ("कंपनी ने मुझे निकाल दिया", None, None),
    ("Company ne mujhe nikal diya", None, None),
    ("मैं बहुत परेशान हूँ", None, None),
    ("Ramesh ne mujhe bataya ki cheque bounce ho gaya", None, None),
    ("Ramesh ne Suresh ko paise diye", None, None),
    ("I am Very upset", None, None),
    ("मैं नेहा गुप्ता हूँ। मकान मालिक मोहन लाल ने 60000 रुपये का डिपॉज़िट वापस नहीं किया।", "नेहा गुप्ता", "मोहन लाल"),
    ("Makaan malik Mohan Lal ne mera deposit wapas nahi kiya", None, "Mohan Lal"),
    ("My landlord Mohan Lal has not returned my deposit.", None, "Mohan Lal"),
    ("Rahul Verma ne 12 May 2025 ko mere ghar se 80,000 rupaye chura liye", None, "Rahul Verma"),
    ("राहुल वर्मा ने कल मुझे मारा", None, "राहुल वर्मा"),
    ("मकान मालिक मोहन लाल ने मुझे बताया कि रमेश चोर है", None, None),
    ("Makaan malik Mohan Lal ne kirayedar ko nikal diya", None, None),
])
def test_who_is_on_which_side(text, petitioner, respondent):
    assert named_parties(text) == (petitioner, respondent)


@pytest.mark.parametrize("text,relief", [
    ("Cheque bounce ho gaya. Mujhe paise wapas chahiye.", "Mujhe paise wapas chahiye."),
    ("चेक बाउंस हो गया। मुझे पैसे वापस चाहिए।", "मुझे पैसे वापस चाहिए।"),
    ("Cheque bounce ho gaya. Mujhe kya karna chahiye?", ""),
    ("They dismissed me. I want Rs. 5,000 and my job back.", "I want Rs. 5,000 and my job back."),
    ("They dismissed me. I want to know my rights.", ""),
])
def test_what_the_user_wants(text, relief):
    assert wanted(text) == relief


def test_names():
    assert named_parties("Mera naam Ramesh Kumar hai aur Suresh Sharma ne mere paise nahi diye")[0] == "Ramesh Kumar"
    assert romanize_name("सुरेश शर्मा") == "Suresh Sharma"
    assert romanize_name("Suresh Sharma") == "Suresh Sharma"


def test_format_inr():
    assert format_inr(12345678) == "Rs. 1,23,45,678"


@pytest.mark.parametrize("text,amount", [
    ("a sum of five lakh rupees", 500000), ("twenty-five thousand rupees", 25000), ("Rupees Two Lakh only", 200000), ("one crore", 10000000),
])
def test_amounts_in_english_words(text, amount):
    assert amounts_in(text) == [amount]


def test_plain_english_number_words_are_not_amounts():
    assert amounts_in("two witnesses saw one man at ten in the morning") == []


@pytest.mark.parametrize("prompt,read,sides", [
    # Stated by the user: the AI's swapped reading is put right.
    ("Mohan Lal hai mera landlord. Deposit nahi diya. Main Neha Gupta hoon.", ("Mohan Lal", "Neha Gupta"), ("Neha Gupta", "Mohan Lal")),
    # Only the AI knows: kept, but as a guess the user is asked to check.
    ("Neha Gupta ka deposit Mohan Lal nahi de raha", ("Neha Gupta", "Mohan Lal"), ("Neha Gupta", "Mohan Lal")),
    # A name that is not in the text is not taken from the AI.
    ("Mera deposit Mohan Lal nahi de raha", ("Ramesh", "Mohan Lal"), (None, "Mohan Lal")),
])
async def test_ai_reading_of_the_parties(monkeypatch, prompt, read, sides):
    from app.nlp import extractor

    async def fake(prompt, cloud):
        return {"petitioner_name": read[0], "respondent_name": read[1]}

    monkeypatch.setattr(extractor, "_llm_extract", fake)
    parties = (await extractor.extract_case_fields(prompt, cloud=object())).parties
    assert tuple(None if p.status == "MISSING" else p.name for p in parties) == sides


@pytest.mark.parametrize("text,date", [
    ("Suresh Sharma ka cheque 15 March 2024 ko bounce ho gaya.", "15 March 2024"),
    ("Mujhe naukri se 3 May 2024 ko nikala gaya.", "3 May 2024"),
    ("Meri shaadi 5 May 2018 ko hui thi aur 3 January 2024 ko usne mujhe ghar se nikala.", "3 January 2024"),
    ("He breached the contract on March 15, 2024.", "15 March 2024"),
    # The day of joining, of the marriage or of a notice is not the day of the dispute.
    ("Maine 1 January 2020 ko company join ki thi. 3 mahine se salary nahi mili.", None),
    ("I joined ABC Pvt Ltd on 1 January 2020. They have not paid my salary.", None),
    ("मेरी शादी 5 मई 2018 को हुई थी। पति मारपीट करता है।", None),
    # Two candidates: the user decides, not the program.
    ("Cheque 15 March 2024 ko diya tha. 20 March 2024 ko bounce ho gaya.", None),
])
async def test_day_of_the_dispute(text, date):
    from app.nlp.extractor import extract_case_fields
    from app.nlp.pipeline import _event_date

    found = (await extract_case_fields(text)).incident_date.value
    assert (dates_in(found) if found else []) == (dates_in(date) if date else [])
    assert _event_date(text) == (date or "")


@pytest.mark.parametrize("text,amounts,monthly", [
    ("3 mahine se salary nahi mili, 25000 mahina hai", [25000], {25000}),
    ("60000 deposit nahi de raha", [60000], set()),
    ("salary 25000 thi", [25000], {25000}),
    ("Rs. 25,000 per month ki naukri", [25000], {25000}),
    ("किराया 15000 है और 40000 जमा नहीं लौटाया", [15000, 40000], {15000}),
    ("500/- fine", [500], set()),
    ("रुपये 3,50,000 और सोने की चेन", [350000], set()),
    ("5 लाख रुपये 2023 में दिए", [500000], set()),
    ("अस्सी हजार रुपये", [80000], set()),
    ("साढ़े तीन लाख रुपये", [350000], set()),
    ("sawa do lakh", [225000], set()),
    ("बारह हजार पाँच सौ रुपये", [12500], set()),
    ("do sau log aaye", [], set()),
    # Not money: a year, a number of days, a phone number, a flat number.
    ("2024 mahine ki baat hai, 100 days ago", [], set()),
    ("loan 2023 mein liya tha", [], set()),
    ("mera number 9876543210 hai, flat 1204", [], set()),
])
def test_money_without_the_word_rupees(text, amounts, monthly):
    assert amounts_in(text) == amounts
    assert monthly_amounts(text) == monthly


def test_hindi_months():
    assert with_hindi_months("5 May 2018 को शादी, May 2018 में") == "5 मई 2018 को शादी, May 2018 में"


@pytest.mark.parametrize("text,case_type", [
    ("मकान मालिक ने 60000 रुपये का डिपॉज़िट वापस नहीं किया। मैंने घर खाली कर दिया।", "Civil"),
    ("My landlord does not return the security deposit for the flat.", "Civil"),
    ("Makaan malik deposit bhi nahi de raha aur mere makaan par kabza kar liya", "Property Dispute"),
])
def test_a_deposit_is_a_claim_for_money(text, case_type):
    assert CaseClassifier().classify(with_gloss(text))["case_type"] == case_type


async def test_an_english_wish_becomes_the_relief():
    from unittest.mock import Mock

    from app.nlp.extractor import extract_case_fields

    offline = Mock(providers=Mock(return_value=[]))
    sheet = await extract_case_fields("They dismissed me on 3 April 2025. I want my job back.", offline)
    assert [r.value for r in sheet.relief_sought] == ["I want my job back."]


@pytest.mark.parametrize("prompt,petitioner,respondent", [
    ("Rahul hit my car at Karol Bagh, Delhi on 3 May 2025.", "[Party 1]", "Rahul"),
    ("I worked at Infosys in Pune. They fired me.", "[Party 1]", "Infosys"),
    ("I am Ramesh Kumar. I lent 5 lakh to Suresh Sharma.", "Ramesh Kumar", "Suresh Sharma"),
    ("Tata Steel failed to deliver goods worth 5 lakh to Shree Traders.", "Shree Traders", "Tata Steel"),
])
async def test_sides_in_english_without_ai(prompt, petitioner, respondent):
    from app.nlp.extractor import extract_case_fields

    sides = {p.role: p.name for p in (await extract_case_fields(prompt)).parties}
    assert (sides["plaintiff"], sides["defendant"]) == (petitioner, respondent)


@pytest.mark.parametrize("text", ["Forty-two thousand rupees", "Forty\u2011two thousand rupees (\u20b942,000)", "forty two thousand rupees"])
def test_an_amount_in_words_is_read_whole(text):
    assert set(amounts_in(text)) == {42_000}


def test_and_joins_the_parts_of_an_amount_in_words():
    assert amounts_in("three lakh and fifty thousand rupees") == [350_000]
    assert amounts_in("Rs 3 lakh and Rs 50,000") == [300_000, 50_000]
