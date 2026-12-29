"""Legal advice: ask, look back, delete."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional, Union

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import advice_limit
from app.core.security import get_current_user
from app.db.postgres import get_db
from app.models.chat_history import ChatHistory
from app.models.user import User
from app.nlp.language import detect_language
from app.services.advice_service import AdviceService, NotLegalError, topic_helpline, topic_title

router = APIRouter()

NOT_LEGAL = {
    "en": "I can only help with legal questions. Tell me about the dispute or the problem: who is involved, what happened and when.",
    "hinglish": "Main sirf legal sawaalon mein madad kar sakta hoon. Apni problem batayein: kaun shamil hai, kya hua aur kab hua.",
    "hi": "मैं केवल कानूनी प्रश्नों में मदद कर सकता हूँ। अपनी समस्या बताएँ: कौन शामिल है, क्या हुआ और कब हुआ।",
}


class Question(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=5, max_length=3000)
    # None = answer in the language of the question
    language: Optional[Literal["en", "hi", "hinglish"]] = None
    engine: Optional[str] = Field(default=None, max_length=100)
    follow_up_to: Optional[str] = Field(default=None, max_length=64)


class Answer(BaseModel):
    type: Literal["answer"] = "answer"
    id: str
    question: str
    answer: str
    category: str
    title: str
    language: str
    applicable_laws: List[str]
    next_steps: List[str]
    to_verify: List[str]
    helpline: str
    disclaimer: str
    written_by: str
    fallback_used: bool
    created_at: datetime

    @classmethod
    def of(cls, row: ChatHistory) -> "Answer":
        return cls(
            id=row.id,
            question=row.question,
            answer=row.answer,
            category=row.category or "general",
            title=topic_title(row.category, row.language),
            language=row.language,
            applicable_laws=row.applicable_laws or [],
            next_steps=row.next_steps or [],
            to_verify=row.to_verify or [],
            helpline=topic_helpline(row.category),
            disclaimer=row.disclaimer or "",
            written_by=row.model_used or "template",
            fallback_used=row.fallback_used,
            created_at=row.created_at,
        )


class NotLegal(BaseModel):
    type: Literal["non_legal"] = "non_legal"
    message: str


@router.post("/ask", response_model=Union[Answer, NotLegal])
@advice_limit
async def ask(
    request: Request,
    payload: Question,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    try:
        row = await AdviceService(db).ask(
            payload.question, current_user, payload.language, payload.engine, payload.follow_up_to
        )
    except NotLegalError:
        return NotLegal(message=NOT_LEGAL[payload.language or detect_language(payload.question)])
    return Answer.of(row)


@router.get("/history", response_model=List[Answer])
async def history(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[Answer]:
    return [Answer.of(row) for row in await AdviceService(db).history(current_user, skip, limit)]


@router.delete("/history")
async def clear_history(
    db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)
) -> Dict[str, int]:
    return {"deleted": await AdviceService(db).delete(current_user)}


@router.delete("/{answer_id}", status_code=204)
async def delete_answer(
    answer_id: str, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)
) -> None:
    if not await AdviceService(db).delete(current_user, answer_id):
        raise HTTPException(status_code=404, detail="Answer not found")
