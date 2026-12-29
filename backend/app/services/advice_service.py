"""Legal advice: checked notes, explained by whichever engine is available."""

import re
import time
from typing import List, Optional

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat_history import ChatHistory, ChatSource
from app.models.user import User
from app.nlp.advice_knowledge import DISCLAIMER, GENERAL, TOPICS, AnswerLanguage, Topic, find_topic
from app.nlp.generator.engine import get_engine
from app.nlp.generator.telemetry import collect_calls
from app.nlp.grounding import CITATION_RE, section_numbers
from app.nlp.language import LANGUAGE_NAMES, detect_language
from app.nlp.relevance import is_legally_relevant
from app.services.ai_settings import load_ai_settings
from app.services.usage_service import record_usage

_TOPICS_BY_ID = {topic.id: topic for topic in TOPICS}
MAX_ANSWER_TOKENS = 1200

# The local model is fine-tuned on these exact words: training/local_model imports them.
ADVICE_SYSTEM = (
    "You explain Indian law to ordinary people in simple {language}. Answer the question directly, in at most three "
    "short paragraphs. Use the checked notes: they are up to date, while IPC, CrPC and the Industrial Disputes Act "
    "have been replaced. Never invent case names, amounts or facts about the person. If the notes do not cover "
    "something, say so and suggest asking a lawyer. Never promise a result. If asked to help forge evidence, file a "
    "false case or hide from the law, refuse and explain the risk. No markdown and no lists."
)


# Laws that were replaced, unless the answer also names the new one (old cases still run under the old law).
_REPLACED = (
    ("the Indian Penal Code, replaced by the Bharatiya Nyaya Sanhita, 2023", r"\bIPC\b|Indian Penal Code|आईपीसी|भारतीय दंड संहिता|भारतीय दण्ड संहिता", r"\bBNS\b|Nyaya Sanhita|बीएनएस|न्याय संहिता"),
    ("the Code of Criminal Procedure, replaced by the Bharatiya Nagarik Suraksha Sanhita, 2023", r"\bCr\.?P\.?C\b|Code of Criminal Procedure|सीआरपीसी|दंड प्रक्रिया संहिता", r"\bBNSS\b|Nagarik Suraksha|बीएनएसएस|नागरिक सुरक्षा"),
    ("the Industrial Disputes Act, replaced by the Industrial Relations Code, 2020", r"Industrial Disputes Act|औद्योगिक विवाद अधिनियम", r"Industrial Relations Code|औद्योगिक संबंध संहिता"),
)  # fmt: skip


def replaced_laws(answer: str, question: str) -> List[str]:
    return [
        f"it names {law}"
        for law, old, new in _REPLACED
        if re.search(old, answer) and not re.search(new, answer) and not re.search(old, question, re.IGNORECASE)
    ]


class NotLegalError(ValueError):
    """The question has nothing to do with law."""


def advice_messages(question: str, topic: Optional[Topic], language: AnswerLanguage, earlier: str = "") -> List[dict]:
    if topic:
        note = topic.notes[language]
        notes = f"{note.title}. {note.summary} {' '.join(note.steps)} ({'; '.join(topic.laws)})"
    else:
        notes = "none for this question"
    user = f"Checked notes: {notes}\n\n{earlier}Question: {question}"
    return [
        {"role": "system", "content": ADVICE_SYSTEM.format(language=LANGUAGE_NAMES[language])},
        {"role": "user", "content": user},
    ]


class AdviceService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def ask(
        self,
        question: str,
        user: User,
        language: Optional[AnswerLanguage] = None,
        engine_id: Optional[str] = None,
        follow_up_to: Optional[str] = None,
    ) -> ChatHistory:
        """Answer in the language of the question unless another one is asked for. Never fails for lack of AI."""
        answer_language: AnswerLanguage = language or detect_language(question)
        previous = await self._owned(follow_up_to, user) if follow_up_to else None
        topic = find_topic(question)
        if topic is None and previous is not None:
            topic = _TOPICS_BY_ID.get(previous.category or "")
        if topic is None and previous is None and not is_legally_relevant(question):
            raise NotLegalError

        earlier = f"Earlier question: {previous.question}\nEarlier answer: {previous.answer}\n\n" if previous else ""
        messages = advice_messages(question, topic, answer_language, earlier)
        given = "\n".join(message["content"] for message in messages)

        def check(text: str) -> List[str]:
            problems = [f"it cites a case that is not in the notes ({c})" for c in CITATION_RE.findall(text) if c not in given]
            if detect_language(text) != answer_language:
                problems.append(f"it is not written in {LANGUAGE_NAMES[answer_language]}")
            return problems + replaced_laws(text, question)

        choice = (await load_ai_settings(self.db)).choice(engine_id)
        started = time.monotonic()
        with collect_calls() as log:
            written = await get_engine().write(
                messages, max_tokens=MAX_ANSWER_TOKENS, choice=choice, check=check,
                simple_english=answer_language == "en" and topic is not None,
            )  # fmt: skip

        note = topic.notes[answer_language] if topic else GENERAL[answer_language]
        answer = written.text.replace("**", "") if written else note.summary
        source = written.source if written else "template"
        row = ChatHistory(
            user_id=user.id,
            source=ChatSource.LEGAL_ASSISTANT,
            question=question,
            answer=answer,
            category=topic.id if topic else "general",
            language=answer_language,
            model_used=source[:100],
            fallback_used=written is None,
            next_steps=list(note.steps),
            applicable_laws=list(topic.laws) if topic else [],
            # Not wrong, but not from the checked notes either: the reader should look these up.
            to_verify=sorted(section_numbers(answer) - section_numbers(given)) if written else [],
            disclaimer=DISCLAIMER[answer_language],
        )
        self.db.add(row)
        await self.db.commit()
        await record_usage(
            self.db, log, task="advice", user_id=user.id, source=source,
            latency_ms=int((time.monotonic() - started) * 1000), language=answer_language,
        )  # fmt: skip
        return row

    async def _owned(self, answer_id: str, user: User) -> Optional[ChatHistory]:
        return (
            await self.db.execute(
                select(ChatHistory).where(ChatHistory.id == answer_id, ChatHistory.user_id == user.id)
            )
        ).scalar_one_or_none()

    async def history(self, user: User, skip: int, limit: int) -> List[ChatHistory]:
        rows = await self.db.execute(
            select(ChatHistory)
            .where(ChatHistory.user_id == user.id, ChatHistory.source == ChatSource.LEGAL_ASSISTANT)
            .order_by(ChatHistory.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(rows.scalars().all())

    async def delete(self, user: User, answer_id: Optional[str] = None) -> int:
        """Delete one answer, or all of the user's answers."""
        query = delete(ChatHistory).where(ChatHistory.user_id == user.id)
        if answer_id:
            query = query.where(ChatHistory.id == answer_id)
        result = await self.db.execute(query)
        await self.db.commit()
        return result.rowcount or 0


def topic_title(category: Optional[str], language: str) -> str:
    topic = _TOPICS_BY_ID.get(category or "")
    notes = topic.notes if topic else GENERAL
    return notes[language if language in notes else "en"].title  # type: ignore[index]


def topic_helpline(category: Optional[str]) -> str:
    topic = _TOPICS_BY_ID.get(category or "")
    return topic.helpline if topic else ""
