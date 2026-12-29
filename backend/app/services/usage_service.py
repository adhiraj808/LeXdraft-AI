"""Stores AI calls and reads them back as the numbers on the admin overview."""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.usage import AIUsage, AppSetting
from app.nlp.generator.telemetry import CallLog

logger = logging.getLogger(__name__)

QUOTA_KEY = "quota:"


def _engine_of(source: str) -> str:
    """'groq:openai/gpt-oss-20b' -> cloud, 'local:...' -> local, 'template' -> template."""
    head = source.partition(":")[0]
    return head if head in ("local", "template") else "cloud"


def _add_calls(db: AsyncSession, log: CallLog, common: Dict[str, Any]) -> None:
    for call in log.calls:
        db.add(
            AIUsage(
                engine=call.engine, provider=call.provider, model=call.model[:150], status=call.status,
                latency_ms=call.latency_ms, tokens=call.tokens, final=False, **common,
            )  # fmt: skip
        )


async def _save_quotas(db: AsyncSession, log: CallLog) -> None:
    for name, quota in log.quotas.items():
        row = await db.get(AppSetting, QUOTA_KEY + name)
        if row:
            row.value = quota
        else:
            db.add(AppSetting(key=QUOTA_KEY + name, value=quota))


async def record_calls(db: AsyncSession, log: CallLog, *, task: str, user_id: Optional[str]) -> None:
    """Save calls that did not produce a draft or an answer (the admin's engine test)."""
    _add_calls(db, log, {"task": task, "user_id": user_id})
    await _save_quotas(db, log)
    await db.commit()


async def record_usage(
    db: AsyncSession, log: CallLog, *, task: str, user_id: Optional[str], source: str, latency_ms: int, language: str
) -> None:
    """Save the calls of one draft or answer. `source` is who wrote the final text.

    Statistics must never cost the user a finished draft, so failures are only logged.
    """
    try:
        common: Dict[str, Any] = {"task": task, "user_id": user_id, "language": language}
        _add_calls(db, log, common)
        provider, _, model = source.partition(":")
        db.add(
            AIUsage(
                engine=_engine_of(source), provider=provider[:30], model=model[:150], status="ok",
                latency_ms=latency_ms, final=True, **common,
            )  # fmt: skip
        )
        await _save_quotas(db, log)
        await db.commit()
    except Exception:
        logger.exception("Could not save AI usage")
        await db.rollback()


async def daily_texts(db: AsyncSession, days: int) -> List[Dict[str, Any]]:
    """Finished drafts and answers per day and engine, including days with none."""
    today = datetime.now(timezone.utc).date()
    first = today - timedelta(days=days - 1)
    day = func.date(AIUsage.created_at)
    rows = (
        await db.execute(
            select(day, AIUsage.engine, func.count())
            .where(AIUsage.final.is_(True), AIUsage.created_at >= datetime.combine(first, datetime.min.time()))
            .group_by(day, AIUsage.engine)
        )
    ).all()
    counts = {(str(date), engine): count for date, engine, count in rows}
    dates = [(first + timedelta(days=offset)).isoformat() for offset in range(days)]
    return [
        {"date": date, **{engine: counts.get((date, engine), 0) for engine in ("cloud", "local", "template")}}
        for date in dates
    ]


async def call_outcomes(db: AsyncSession, days: int) -> Dict[str, Dict[str, int]]:
    """provider -> {status: number of calls}."""
    since = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=days)
    rows = (
        await db.execute(
            select(AIUsage.provider, AIUsage.status, func.count())
            .where(AIUsage.final.is_(False), AIUsage.created_at >= since)
            .group_by(AIUsage.provider, AIUsage.status)
        )
    ).all()
    outcomes: Dict[str, Dict[str, int]] = {}
    for provider, status, count in rows:
        outcomes.setdefault(provider, {})[status] = count
    return outcomes


async def last_calls(db: AsyncSession) -> Dict[str, Dict[str, Any]]:
    """provider -> its most recent call, whichever process made it."""
    newest = select(func.max(AIUsage.id)).where(AIUsage.final.is_(False)).group_by(AIUsage.provider)
    rows = (await db.execute(select(AIUsage).where(AIUsage.id.in_(newest)))).scalars().all()
    return {
        row.provider: {"status": row.status, "at": row.created_at, "latency_ms": row.latency_ms, "model": row.model}
        for row in rows
    }


async def provider_quotas(db: AsyncSession) -> Dict[str, Any]:
    rows = (await db.execute(select(AppSetting).where(AppSetting.key.startswith(QUOTA_KEY)))).scalars().all()
    return {row.key[len(QUOTA_KEY) :]: row.value for row in rows}
