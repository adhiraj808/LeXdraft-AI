"""What the writing screens need to know about the AI: engines to pick from and the user's own limits."""

from typing import Any, Dict, List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import current_usage
from app.core.security import get_current_user
from app.db.postgres import get_db
from app.models.user import User
from app.services.ai_settings import load_ai_settings

router = APIRouter()


@router.get("/engines")
async def list_engines(
    db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    return (await load_ai_settings(db)).public_engines()


@router.get("/limits")
async def my_limits(current_user: User = Depends(get_current_user)) -> Dict[str, Any]:
    """How many drafts and questions the user has left in the current window."""
    return {rule: current_usage(rule, current_user.id) for rule in ("drafts", "advice")}
