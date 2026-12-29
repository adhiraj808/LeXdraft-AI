"""AI usage log and runtime settings, shared by the API and the worker through the database."""

from datetime import datetime
from typing import Any, Optional

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.postgres import Base


class AIUsage(Base):
    """One row per AI call, plus one row (final=True) per finished draft or answer."""

    __tablename__ = "ai_usage"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    user_id: Mapped[Optional[str]] = mapped_column(
        String, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    task: Mapped[str] = mapped_column(String(20))  # draft | advice
    engine: Mapped[str] = mapped_column(String(20))  # cloud | local | template
    provider: Mapped[str] = mapped_column(String(30))
    model: Mapped[str] = mapped_column(String(150), default="")
    status: Mapped[str] = mapped_column(String(20))  # see app.nlp.generator.telemetry.CallStatus
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)
    tokens: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    language: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    final: Mapped[bool] = mapped_column(Boolean, default=False)


class AppSetting(Base):
    """Key/value settings changed at runtime from the admin panel."""

    __tablename__ = "app_settings"

    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    value: Mapped[Any] = mapped_column(JSON)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
