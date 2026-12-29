"""Admin endpoints: view + manage all users, cases, drafts, and AI configuration.

Access: only users with role == "admin" (403 otherwise).
"""

import logging
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import RULES, block_log, current_usage
from app.core.security import get_current_user
from app.db.postgres import get_db
from app.db.redis_client import delete_case_cache
from app.models.case import Case, Draft
from app.models.chat_history import ChatHistory, ChatSource
from app.models.usage import AIUsage
from app.models.user import User
from app.nlp.generator.cloud import PROVIDERS, CloudGenerator
from app.nlp.generator.engine import get_engine
from app.nlp.generator.telemetry import collect_calls
from app.services import usage_service as usage
from app.services.ai_settings import AISettings, is_built_in, load_ai_settings, save_ai_settings

logger = logging.getLogger(__name__)
router = APIRouter()

MAX_MODELS = 50


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    return current_user


def audit_log(admin_user: User, action: str, target: str, details: dict = None):
    """Log admin actions for audit trail."""
    audit_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": str(uuid.uuid4())[:8],
        "admin_id": admin_user.id,
        "admin_username": admin_user.username,
        "action": action,
        "target": target,
        "details": details or {},
    }
    logger.info(f"AUDIT: {audit_entry}")
    return audit_entry


# ---------- Pydantic Models ----------


class AdminUserItem(BaseModel):
    id: str
    email: str
    username: str
    full_name: Optional[str] = None
    role: str
    is_active: bool
    created_at: datetime
    case_count: int = 0

    class Config:
        from_attributes = True


class AdminCaseItem(BaseModel):
    id: str
    title: str
    case_type: Optional[str] = None
    status: str
    user_id: str
    user_email: str = ""
    has_draft: bool = False
    model_used: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RoleUpdate(BaseModel):
    role: str


class ModelAdd(BaseModel):
    # The model's name at the provider, for example "openai/gpt-oss-120b"
    id: str = Field(min_length=1, max_length=100, pattern=r"^[A-Za-z0-9_./:-]+$")
    label: str = Field(min_length=1, max_length=60)
    provider: Literal["groq", "hf", "openai"]


class BlockUserRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=64)
    remove_data: bool = False


class UnblockUserRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=64)


class DeleteUserDataRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=64)


class AISettingsUpdate(BaseModel):
    enabled: Optional[bool] = None
    engine: Optional[str] = Field(default=None, max_length=100)


# ---------- Helpers ----------


def _escape_like(text: str) -> str:
    """'%' and '_' typed into a search box are characters, not wildcards."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


async def _get_user_or_404(db: AsyncSession, user_id: str) -> User:
    user = (
        await db.execute(select(User).where(User.id == user_id))
    ).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


async def _delete_user_data(db: AsyncSession, user_id: str) -> List[str]:
    """Delete every case (and its draft) and every advice chat of a user with bulk statements.

    Returns the deleted case ids so the caller can clear their cache entries once the
    transaction has been committed.
    """
    case_ids = list(
        (await db.execute(select(Case.id).where(Case.user_id == user_id)))
        .scalars()
        .all()
    )
    # Questions put to the legal assistant are as private as the cases.
    await db.execute(
        delete(ChatHistory).where(ChatHistory.user_id == user_id).execution_options(synchronize_session=False)
    )
    if case_ids:
        keep_session_state = {"synchronize_session": False}
        await db.execute(
            delete(Draft)
            .where(Draft.case_id.in_(select(Case.id).where(Case.user_id == user_id)))
            .execution_options(**keep_session_state)
        )
        await db.execute(
            delete(Case)
            .where(Case.user_id == user_id)
            .execution_options(**keep_session_state)
        )
    return case_ids


async def _forget_cached_cases(case_ids: List[str]) -> None:
    for case_id in case_ids:
        await delete_case_cache(case_id)  # best-effort helper: never raises


# ---------- Admin Routes ----------


@router.get("/users")
async def admin_list_users(
    q: str = Query("", max_length=100),
    skip: int = Query(0, ge=0),
    limit: int = Query(25, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
) -> Dict[str, Any]:
    query = select(User)
    if q.strip():
        like = f"%{_escape_like(q.strip())}%"
        query = query.where(
            or_(*(column.ilike(like, escape="\\") for column in (User.email, User.username, User.full_name)))
        )
    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar_one()
    users = (await db.execute(query.order_by(User.created_at.desc()).offset(skip).limit(limit))).scalars().all()
    cases_per_user = await db.execute(
        select(Case.user_id, func.count(Case.id)).where(Case.user_id.in_([u.id for u in users])).group_by(Case.user_id)
    )
    counts = {user_id: number for user_id, number in cases_per_user}
    items = [
        AdminUserItem(
            id=u.id,
            email=u.email,
            username=u.username,
            full_name=u.full_name,
            role=u.role,
            is_active=u.is_active,
            created_at=u.created_at,
            case_count=counts.get(u.id, 0),
        )
        for u in users
    ]
    return {"items": items, "total": total}


@router.patch("/users/{user_id}", response_model=AdminUserItem)
async def admin_set_role(
    request: Request,
    user_id: str,
    payload: RoleUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if payload.role not in ("admin", "advocate"):
        raise HTTPException(status_code=400, detail="role must be admin or advocate")
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot change your own role")
    user = await _get_user_or_404(db, user_id)
    old_role = user.role
    user.role = payload.role
    await db.commit()
    await db.refresh(user)
    case_count = (
        await db.execute(select(func.count(Case.id)).where(Case.user_id == user.id))
    ).scalar_one()
    audit_log(
        admin,
        "update_user_role",
        "user",
        {"user_id": user_id, "old_role": old_role, "new_role": payload.role},
    )
    return AdminUserItem(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
        case_count=case_count,
    )


@router.delete("/users/{user_id}", status_code=204)
async def admin_delete_user(
    request: Request,
    user_id: str,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    user = await _get_user_or_404(db, user_id)
    email = user.email
    case_ids = await _delete_user_data(db, user_id)
    await db.execute(
        delete(User)
        .where(User.id == user_id)
        .execution_options(synchronize_session=False)
    )
    await db.commit()
    await _forget_cached_cases(case_ids)
    audit_log(
        admin,
        "delete_user",
        "user",
        {"user_id": user_id, "email": email, "cases_deleted": len(case_ids)},
    )


@router.get("/cases")
async def admin_list_cases(
    q: str = Query("", max_length=100),
    status: Literal["", "pending", "processing", "completed", "failed"] = "",
    skip: int = Query(0, ge=0),
    limit: int = Query(25, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
) -> Dict[str, Any]:
    query = (
        select(Case, User.email, Draft.id, Draft.model_used)
        .join(User, User.id == Case.user_id)
        .outerjoin(Draft, Draft.case_id == Case.id)
    )
    if status:
        query = query.where(Case.status == status)
    if q.strip():
        like = f"%{_escape_like(q.strip())}%"
        query = query.where(or_(Case.title.ilike(like, escape="\\"), User.email.ilike(like, escape="\\")))
    total = (
        await db.execute(select(func.count()).select_from(query.with_only_columns(Case.id).subquery()))
    ).scalar_one()
    rows = (await db.execute(query.order_by(Case.created_at.desc()).offset(skip).limit(limit))).all()
    items = [
        AdminCaseItem(
            id=case.id,
            title=case.title,
            case_type=case.case_type,
            status=case.status,
            user_id=case.user_id,
            user_email=email or "",
            has_draft=draft_id is not None,
            model_used=model_used,
            created_at=case.created_at,
        )
        for case, email, draft_id, model_used in rows
    ]
    return {"items": items, "total": total}


@router.delete("/cases/{case_id}", status_code=204)
async def admin_delete_case(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    owner_id = (
        await db.execute(select(Case.user_id).where(Case.id == case_id))
    ).scalar_one_or_none()
    if owner_id is None:
        raise HTTPException(status_code=404, detail="Case not found")
    await db.execute(
        delete(Draft)
        .where(Draft.case_id == case_id)
        .execution_options(synchronize_session=False)
    )
    await db.execute(
        delete(Case)
        .where(Case.id == case_id)
        .execution_options(synchronize_session=False)
    )
    await db.commit()
    await delete_case_cache(case_id)
    audit_log(admin, "delete_case", "case", {"case_id": case_id, "owner_id": owner_id})


@router.post("/cases/{case_id}/reprocess", status_code=202)
async def admin_reprocess_case(
    case_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Reset a stuck/failed case to pending and queue it for processing again via Arq."""
    from app.services.case_service import CaseService

    case = (
        await db.execute(select(Case).where(Case.id == case_id))
    ).scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    case.status = "pending"
    await db.commit()
    service = CaseService(db)
    job_id = await service.enqueue_processing(case.id)
    audit_log(admin, "reprocess_case", "case", {"case_id": case_id})
    return {
        "id": case.id,
        "status": "pending",
        "job_id": job_id,
        "message": "Case queued for processing again.",
    }


# ---------- Overview ----------

PROVIDER_NAMES = {"groq": "Groq", "hf": "Hugging Face", "openai": "Custom API", "local": "Local model"}


@router.get("/overview")
async def admin_overview(
    days: int = Query(14, ge=7, le=90),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
) -> Dict[str, Any]:
    """Everything on the overview: the engine chain, texts written per day, quotas and rate limits."""
    config = await load_ai_settings(db)
    latest = await usage.last_calls(db)
    quotas = await usage.provider_quotas(db)
    local = get_engine().local

    clouds = [
        {
            "id": provider,
            "name": PROVIDER_NAMES[provider],
            "model": CloudGenerator.endpoint(provider)[2],
            "ready": CloudGenerator.configured(provider),
            "problem": None if CloudGenerator.configured(provider) else "No API key in .env",
            "last_call": latest.get(provider),
            "quota": quotas.get(provider),
        }
        for provider in PROVIDERS
    ]
    counts = {
        "users": select(func.count(User.id)),
        "blocked_users": select(func.count(User.id)).where(User.is_active.is_(False)),
        "cases": select(func.count(Case.id)),
        "failed_cases": select(func.count(Case.id)).where(Case.status == "failed"),
        "questions": select(func.count(ChatHistory.id)).where(ChatHistory.source == ChatSource.LEGAL_ASSISTANT),
    }
    return {
        "totals": {name: (await db.execute(query)).scalar_one() for name, query in counts.items()},
        "ai": {"enabled": config.enabled, "engine": config.engine},
        "chain": {
            "cloud": clouds,
            "local": {
                "id": "local",
                "name": PROVIDER_NAMES["local"],
                "model": local.model_name,
                "ready": local.is_available(),
                "problem": local.problem(),
                "last_call": latest.get("local"),
            },
        },
        "daily": await usage.daily_texts(db, days),
        "calls": await usage.call_outcomes(db, days),
        "limits": await _limits(db),
    }


async def _limits(db: AsyncSession) -> Dict[str, Any]:
    """Each rule with the people closest to it right now, plus what was refused since the server started."""
    recent = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=1)
    active = (
        await db.execute(
            select(User.id, User.email).where(User.id.in_(select(AIUsage.user_id).where(AIUsage.created_at >= recent)))
        )
    ).all()
    emails = {user_id: email for user_id, email in active}
    rules = []
    for rule, value in RULES.items():
        people = []
        if rule in ("drafts", "advice"):
            people = [{"email": email, **current_usage(rule, user_id)} for user_id, email in emails.items()]
            people = sorted((p for p in people if p["used"]), key=lambda p: -p["used"])[:5]
        rules.append({"id": rule, "limit": value, "blocked": block_log.counts[rule], "people": people})
    blocked_ids = {entry["user_id"] for entry in block_log.recent if entry["user_id"]} - set(emails)
    if blocked_ids:
        rows = await db.execute(select(User.id, User.email).where(User.id.in_(blocked_ids)))
        emails.update({user_id: email for user_id, email in rows.all()})
    return {
        "since": block_log.started_at.isoformat(),
        "rules": rules,
        "recent_blocks": [
            {"at": e["at"], "rule": e["rule"], "who": emails.get(e["user_id"] or "") or e["ip"]} for e in block_log.recent
        ],
    }


# ---------- AI Configuration Routes ----------


def _ai_state(config: AISettings) -> Dict[str, Any]:
    return {
        "enabled": config.enabled,
        "engine": config.engine,
        "engines": [{**engine, "built_in": is_built_in(engine["id"])} for engine in config.engines()],
    }


@router.get("/ai")
async def admin_get_ai(db: AsyncSession = Depends(get_db), admin: User = Depends(require_admin)) -> Dict[str, Any]:
    return _ai_state(await load_ai_settings(db))


@router.patch("/ai")
async def admin_update_ai(
    payload: AISettingsUpdate, db: AsyncSession = Depends(get_db), admin: User = Depends(require_admin)
) -> Dict[str, Any]:
    """Switch AI writing on or off, or change the default engine. Applies to the next draft or question."""
    config = await load_ai_settings(db)
    if payload.enabled is not None:
        config.enabled = payload.enabled
    if payload.engine is not None:
        if not config.has(payload.engine):
            raise HTTPException(status_code=400, detail=f"Unknown engine: {payload.engine}")
        config.engine = payload.engine
    await save_ai_settings(db, config)
    audit_log(admin, "update_ai", "system", payload.model_dump(exclude_none=True))
    return _ai_state(config)


@router.post("/ai/models", status_code=201)
async def admin_add_model(
    payload: ModelAdd, db: AsyncSession = Depends(get_db), admin: User = Depends(require_admin)
) -> Dict[str, Any]:
    """Offer another cloud model of a provider that already has an API key."""
    config = await load_ai_settings(db)
    if config.has(payload.id):
        raise HTTPException(status_code=400, detail=f"{payload.id} is already in the list")
    if len(config.models) >= MAX_MODELS:
        raise HTTPException(status_code=400, detail=f"At most {MAX_MODELS} models can be added")
    config.models = [*config.models, payload.model_dump()]
    await save_ai_settings(db, config)
    audit_log(admin, "add_model", "system", payload.model_dump())
    return _ai_state(config)


# ":path" because model names contain slashes
@router.delete("/ai/models/{model_id:path}")
async def admin_delete_model(
    model_id: str, db: AsyncSession = Depends(get_db), admin: User = Depends(require_admin)
) -> Dict[str, Any]:
    config = await load_ai_settings(db)
    if not any(model["id"] == model_id for model in config.models):
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
    config.models = [model for model in config.models if model["id"] != model_id]
    if config.engine == model_id:
        config.engine = "auto"
    await save_ai_settings(db, config)
    audit_log(admin, "delete_model", "system", {"model_id": model_id})
    return _ai_state(config)


@router.post("/ai/test/{engine_id:path}")
async def admin_test_engine(
    engine_id: str, db: AsyncSession = Depends(get_db), admin: User = Depends(require_admin)
) -> Dict[str, Any]:
    """Send one short request to an engine and report how it went."""
    choice = (await load_ai_settings(db)).choice(engine_id)
    messages = [{"role": "user", "content": "Reply with the single word: ready"}]
    engine = get_engine()
    with collect_calls() as log:
        if choice.mode == "local":
            problem = engine.local.problem()
            if problem:
                return {"ok": False, "message": problem}
            await engine.local.call(messages, 50)
        elif choice.mode == "auto" and choice.provider:
            if not CloudGenerator.configured(choice.provider):
                return {"ok": False, "message": "No API key in .env"}
            await engine.cloud.call(choice.provider, messages, 200, choice.model)
        else:
            raise HTTPException(status_code=400, detail="Only a single cloud or local engine can be tested")
    call = log.calls[-1]
    await usage.record_calls(db, log, task="test", user_id=admin.id)
    reasons = {
        "offline": "Could not reach the provider: check the internet connection",
        "rate_limited": "The provider's rate limit is used up",
        "error": "The provider returned an error: check the API key and model name",
    }
    ok = call.status == "ok"
    return {"ok": ok, "message": "Working" if ok else reasons.get(call.status, call.status), "latency_ms": call.latency_ms}


# ---------- User Management ----------


@router.post("/block-user")
async def admin_block_user(
    request: Request,
    payload: BlockUserRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Deactivate a user (their token stops working immediately) and optionally delete their data."""
    if payload.user_id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot block yourself")
    user = await _get_user_or_404(db, payload.user_id)
    if user.role == "admin":
        raise HTTPException(
            status_code=400, detail="Cannot block an admin; remove the admin role first"
        )
    user.is_active = False
    case_ids: List[str] = []
    if payload.remove_data:
        case_ids = await _delete_user_data(db, user.id)
    await db.commit()
    await _forget_cached_cases(case_ids)
    audit_log(
        admin,
        "block_user",
        "user",
        {"user_id": payload.user_id, "remove_data": payload.remove_data},
    )
    return {"success": True, "message": f"User {user.username} blocked"}


@router.post("/unblock-user")
async def admin_unblock_user(
    request: Request,
    payload: UnblockUserRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Re-activate a blocked user."""
    user = await _get_user_or_404(db, payload.user_id)
    user.is_active = True
    await db.commit()
    audit_log(admin, "unblock_user", "user", {"user_id": payload.user_id})
    return {"success": True, "message": f"User {user.username} unblocked"}


@router.post("/delete-user-data")
async def admin_delete_user_data(
    request: Request,
    payload: DeleteUserDataRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Delete all cases and drafts of a user (the account itself is kept)."""
    user = await _get_user_or_404(db, payload.user_id)
    case_ids = await _delete_user_data(db, user.id)
    await db.commit()
    await _forget_cached_cases(case_ids)
    audit_log(
        admin,
        "delete_user_data",
        "user",
        {"user_id": payload.user_id, "cases_deleted": len(case_ids)},
    )
    return {
        "success": True,
        "message": f"Deleted {len(case_ids)} case(s) and all advice chats of {user.username}",
    }
