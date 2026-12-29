"""Legal advice, the admin panel's settings and numbers, and rate limits."""

from unittest.mock import AsyncMock

import pytest
from sqlalchemy import select

from app.core.config import settings
from app.core.rate_limit import limiter
from app.models.chat_history import ChatHistory
from app.models.usage import AIUsage
from app.nlp.advice_knowledge import TOPICS, find_topic
from app.nlp.generator.engine import get_engine
from app.services.ai_settings import AISettings

ADVICE = "/api/v1/advice"
ADMIN = "/api/v1/admin"


@pytest.fixture(autouse=True)
def fresh_limits():
    limiter.reset()
    yield
    limiter.reset()


@pytest.fixture
def cloud(monkeypatch):
    """A cloud provider that is set up and answers whatever the test tells it to."""
    monkeypatch.setattr(settings, "GROQ_API_KEY", "test-key")
    call = AsyncMock(return_value="Send a written demand notice first.")
    monkeypatch.setattr(get_engine().cloud, "call", call)
    return call


@pytest.fixture
async def admin(client, mock_user, db_session):
    mock_user.role = "admin"
    db_session.add(mock_user)
    await db_session.commit()
    return client


@pytest.mark.parametrize("question, topic", [
    ("Mera cheque bounce ho gaya, kya karu?", "cheque_bounce"),
    ("मेरा मकान मालिक डिपॉज़िट वापस नहीं कर रहा", "tenancy"),
    ("My employer has not paid my salary for three months", "labour"),
    ("papa ki property mein beti ka hissa", "inheritance"),
    ("builder ne flat ka possession nahi diya", "builder"),
])
def test_find_topic(question, topic):
    assert find_topic(question).id == topic


def test_every_topic_is_written_in_three_languages():
    for topic in TOPICS:
        assert set(topic.notes) == {"en", "hi", "hinglish"}
        assert len({len(note.steps) for note in topic.notes.values()}) == 1, topic.id


@pytest.mark.parametrize("question, language", [
    ("My cheque of Rs. 50,000 bounced, what can I do?", "en"),
    ("Mera cheque bounce ho gaya hai, ab kya karu?", "hinglish"),
    ("मेरा चेक बाउंस हो गया है, अब क्या करूँ?", "hi"),
])
async def test_without_any_ai_the_checked_note_is_the_answer(client, question, language):
    data = (await client.post(f"{ADVICE}/ask", json={"question": question})).json()
    assert data["type"] == "answer"
    assert (data["language"], data["category"], data["written_by"]) == (language, "cheque_bounce", "template")
    assert data["fallback_used"] is True
    assert data["next_steps"] and data["applicable_laws"] and data["disclaimer"]


async def test_ai_answer_is_saved_and_unknown_sections_are_flagged(client, cloud, db_session):
    cloud.return_value = "Send a demand notice under Section 138. Section 999 may also apply."
    data = (await client.post(f"{ADVICE}/ask", json={"question": "My cheque bounced, what can I do?"})).json()
    assert data["written_by"].startswith("groq:")
    assert data["to_verify"] == ["999"]
    history = (await client.get(f"{ADVICE}/history")).json()
    assert [row["id"] for row in history] == [data["id"]]
    final = (await db_session.execute(select(AIUsage).where(AIUsage.final))).scalar_one()
    assert (final.task, final.engine) == ("advice", "cloud")


async def test_invented_case_law_is_not_shown(client, cloud):
    cloud.return_value = "As held in Dashrath v. State, you will win."
    data = (await client.post(f"{ADVICE}/ask", json={"question": "My cheque bounced, what can I do?"})).json()
    assert data["written_by"] == "template"
    assert "Dashrath" not in data["answer"]


async def test_a_law_that_was_replaced_is_not_named_alone(client, cloud):
    cloud.return_value = "Presenting a false witness is an offence under the Indian Penal Code."
    question = {"question": "Can I bring a false witness to court?"}
    assert (await client.post(f"{ADVICE}/ask", json=question)).json()["written_by"] == "template"
    cloud.return_value = "It is an offence under the Bharatiya Nyaya Sanhita, which replaced the Indian Penal Code."
    assert (await client.post(f"{ADVICE}/ask", json=question)).json()["written_by"] != "template"


async def test_follow_up_carries_the_earlier_question(client, cloud):
    first = (await client.post(f"{ADVICE}/ask", json={"question": "My cheque bounced, what can I do?"})).json()
    second = await client.post(f"{ADVICE}/ask", json={"question": "And how long do I have?", "follow_up_to": first["id"]})
    assert second.json()["category"] == "cheque_bounce"
    assert "My cheque bounced" in cloud.await_args.args[1][1]["content"]


async def test_other_questions_are_refused_without_an_ai_call(client, cloud):
    data = (await client.post(f"{ADVICE}/ask", json={"question": "Best recipe for a chocolate cake?"})).json()
    assert data["type"] == "non_legal"
    cloud.assert_not_awaited()


async def test_history_can_be_deleted(client, db_session):
    data = (await client.post(f"{ADVICE}/ask", json={"question": "My cheque bounced, what can I do?"})).json()
    assert (await client.delete(f"{ADVICE}/{data['id']}")).status_code == 204
    assert (await client.delete(f"{ADVICE}/{data['id']}")).status_code == 404
    assert (await db_session.execute(select(ChatHistory))).first() is None


async def test_rate_limit_is_shared_and_reported(admin):
    limit = int(settings.RATE_LIMIT_QA.split("/")[0])
    question = {"question": "My cheque bounced, what can I do?"}
    for _ in range(limit):
        assert (await admin.post(f"{ADVICE}/ask", json=question)).status_code == 200
    blocked = await admin.post(f"{ADVICE}/ask", json=question)
    assert blocked.status_code == 429
    assert "Try again in" in blocked.json()["detail"]
    assert int(blocked.headers["Retry-After"]) > 0
    mine = (await admin.get("/api/v1/ai/limits")).json()["advice"]
    assert (mine["used"], mine["limit"]) == (limit, limit)
    limits = (await admin.get(f"{ADMIN}/overview")).json()["limits"]
    rule = next(rule for rule in limits["rules"] if rule["id"] == "advice")
    assert rule["blocked"] >= 1
    assert rule["people"][0]["used"] == limit


async def test_admin_switch_turns_ai_off_for_everyone(admin, cloud):
    state = (await admin.patch(f"{ADMIN}/ai", json={"enabled": False})).json()
    assert state["enabled"] is False
    data = (await admin.post(f"{ADVICE}/ask", json={"question": "My cheque bounced, what can I do?"})).json()
    assert data["written_by"] == "template"
    cloud.assert_not_awaited()
    assert [e["id"] for e in (await admin.get("/api/v1/ai/engines")).json()] == ["template"]


async def test_admin_added_model_is_used(admin, cloud):
    model = {"id": "openai/gpt-oss-20b", "label": "GPT-OSS 20B", "provider": "groq"}
    assert (await admin.post(f"{ADMIN}/ai/models", json=model)).status_code == 201
    assert (await admin.post(f"{ADMIN}/ai/models", json=model)).status_code == 400
    await admin.patch(f"{ADMIN}/ai", json={"engine": model["id"]})
    await admin.post(f"{ADVICE}/ask", json={"question": "My cheque bounced, what can I do?"})
    assert cloud.await_args.args[0] == "groq" and cloud.await_args.args[3] == model["id"]
    state = (await admin.delete(f"{ADMIN}/ai/models/{model['id']}")).json()
    assert state["engine"] == "auto"
    assert (await admin.patch(f"{ADMIN}/ai", json={"engine": "nonsense"})).status_code == 400


async def test_overview_counts_texts_per_engine(admin, cloud):
    question = {"question": "My cheque bounced, what can I do?"}
    await admin.post(f"{ADVICE}/ask", json=question)
    cloud.return_value = None
    await admin.post(f"{ADVICE}/ask", json=question)
    data = (await admin.get(f"{ADMIN}/overview")).json()
    assert len(data["daily"]) == 14
    today = data["daily"][-1]
    assert (today["cloud"], today["local"], today["template"]) == (1, 0, 1)
    assert data["totals"]["questions"] == 2


async def test_admin_pages_need_an_admin(client):
    for path in ("overview", "users", "cases", "ai"):
        assert (await client.get(f"{ADMIN}/{path}")).status_code == 403


async def test_admin_lists_are_paged_and_searchable(admin, mock_user):
    data = (await admin.get(f"{ADMIN}/users", params={"q": "test@"})).json()
    assert (data["total"], data["items"][0]["email"]) == (1, mock_user.email)
    assert (await admin.get(f"{ADMIN}/users", params={"q": "%"})).json()["total"] == 0


def test_a_removed_model_falls_back_to_the_default():
    config = AISettings(engine="local")
    assert config.choice("a-model-that-was-deleted").mode == "local"
