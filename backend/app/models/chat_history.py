"""Saved legal advice: one row per question and answer."""

import uuid
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.postgres import Base


class ChatSource(PyEnum):
    LEGAL_ASSISTANT = "legal_assistant"
    AI_CHAT = "ai_chat"
    CASE_CHAT = "case_chat"


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    case_id: Mapped[Optional[str]] = mapped_column(
        String, ForeignKey("cases.id", ondelete="SET NULL"), index=True, nullable=True
    )
    source: Mapped[ChatSource] = mapped_column(Enum(ChatSource), default=ChatSource.LEGAL_ASSISTANT)

    question: Mapped[str] = mapped_column(Text, nullable=False)
    answer: Mapped[str] = mapped_column(Text, nullable=False)

    # Topic id in app.nlp.advice_knowledge, or "general"
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    language: Mapped[str] = mapped_column(String(10), default="en")  # en | hi | hinglish
    model_used: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    # True when no AI engine answered and the checked note was shown instead
    fallback_used: Mapped[bool] = mapped_column(default=False)

    key_points: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    next_steps: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    applicable_laws: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    # Sections an AI answer cites that are not in the checked notes
    to_verify: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    disclaimer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
