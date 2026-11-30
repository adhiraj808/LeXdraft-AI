import asyncio
import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.rate_limit import limiter
from app.core.security import get_current_user
from app.db.postgres import get_db
from app.models.case import Case
from app.models.user import User
from app.schemas.case import (
    CaseListItem,
    CaseResponse,
    CaseSubmit,
    PromptSubmit,
    RegenerateRequest,
)
from app.services.case_service import CaseService
from app.utils.pdf_generator import generate_pdf_bytes

logger = logging.getLogger(__name__)
router = APIRouter()

TERMINAL_STATUSES = ("completed", "failed")
# Hard cap for one progress stream, so abandoned connections cannot pile up forever.
SSE_MAX_SECONDS = 600
SSE_POLL_SECONDS = 15


def get_nlp(request: Request):
    nlp = getattr(request.app.state, "nlp_pipeline", None)
    if nlp is None:
        raise HTTPException(
            status_code=503, detail="AI pipeline is not initialised yet"
        )
    return nlp


@router.post("/submit", status_code=202)
@limiter.limit(settings.RATE_LIMIT_DRAFTS)
async def submit_case(
    request: Request,
    payload: CaseSubmit,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = CaseService(db)
    case = await service.create_case(payload, current_user)
    # Enqueue for background processing via Arq
    job_id = await service.enqueue_processing(case.id, strict=False)
    return {
        "id": case.id,
        "title": case.title,
        "status": case.status,
        "created_at": case.created_at.isoformat(),
        "job_id": job_id,
        "message": "Case submitted. AI is generating your draft.",
    }


@router.post("/prompt", status_code=202)
@limiter.limit(settings.RATE_LIMIT_DRAFTS)
async def submit_case_prompt(
    request: Request,
    payload: PromptSubmit,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = CaseService(db)
    
    # First, check if the prompt is legally relevant
    is_legal = await service._is_legally_relevant(payload.prompt)
    
    if not is_legal:
        # Non-legal query: return a polite, helpful response (not an error)
        return JSONResponse(
            status_code=200,
            content={
                "type": "non_legal",
                "message": (
                    "I can only help with legal matters such as drafting legal documents, "
                    "understanding legal procedures, or answering legal questions. "
                    "Your question about programming concepts is outside my scope. "
                    "For programming help, I'd recommend checking documentation, tutorials, "
                    "or programming-focused forums."
                ),
                "suggestions": [
                    "Cheque bounce case under Section 138 NI Act",
                    "Divorce petition on grounds of cruelty",
                    "Contract breach and recovery of dues",
                    "FIR quashing or anticipatory bail",
                    "Property dispute or partition suit"
                ],
                "can_help_with": "Legal drafting, case analysis, document review, legal Q&A"
            }
        )
    
    # Legal prompt - proceed with case creation
    service = CaseService(db)
    case = await service.create_case_from_prompt(payload.prompt, current_user)
    
    # Check if the extracted information is sufficient for a complete draft
    missing_info = await _check_missing_info(case)
    job_id = await service.enqueue_processing(case.id, strict=True)
    
    response = {
        "id": case.id,
        "title": case.title,
        "status": case.status,
        "created_at": case.created_at.isoformat(),
        "job_id": job_id,
        "message": "Prompt received. AI is extracting details and generating your draft.",
    }
    
    # If information is vague/missing, add a note to the response
    if missing_info:
        response["missing_info"] = missing_info
        response["message"] += " Some details are missing — the draft will have placeholders for missing information."
    
    return response


async def _check_missing_info(case) -> list[str]:
    """Check if the case has enough information for a complete draft."""
    missing = []
    if not case.petitioner_name:
        missing.append("Petitioner/Complainant name")
    if not case.respondent_name:
        missing.append("Respondent/Accused name")
    if not case.incident_date:
        missing.append("Date of incident")
    if not case.sections_alleged:
        missing.append("Legal sections/statutes involved")
    if not case.case_description or len(case.case_description.strip()) < 50:
        missing.append("Detailed facts of the case")
    if not case.relief_sought:
        missing.append("Relief/remedy sought")
    return missing


@router.get("/", response_model=List[CaseListItem])
async def list_cases(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = CaseService(db)
    return await service.list_cases(current_user, skip=skip, limit=limit)


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = CaseService(db)
    case = await service.get_case(case_id, current_user)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return case


@router.post("/{case_id}/regenerate")
@limiter.limit(settings.RATE_LIMIT_DRAFTS)
async def regenerate_section(
    request: Request,
    case_id: str,
    payload: RegenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = CaseService(db)
    nlp = get_nlp(request)

    if payload.section == "all":
        # Regenerating all 7 sections takes minutes - queue it like a new case;
        # the client polls GET /cases/{id} for the result.
        case = await service.get_case(case_id, current_user)
        if not case:
            raise HTTPException(status_code=404, detail="Case not found")
        case.status = "pending"
        await db.commit()
        job_id = await service.enqueue_processing(case.id, strict=False)
        return JSONResponse(
            status_code=202,
            content={
                "section": "all",
                "status": "pending",
                "job_id": job_id,
                "message": "Draft regeneration queued.",
            },
        )

    try:
        return await service.regenerate_section(
            case_id=case_id,
            section=payload.section,
            user=current_user,
            nlp_pipeline=nlp,
            additional_context=payload.additional_context,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        logger.error(f"Regeneration failed for case {case_id}: {e}")
        raise HTTPException(
            status_code=503,
            detail="The AI pipeline is not ready. Please retry shortly.",
        )


@router.get("/{case_id}/export/pdf")
async def export_pdf(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = CaseService(db)
    case = await service.get_case(case_id, current_user)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    if not case.draft:
        raise HTTPException(status_code=404, detail="Draft not yet generated")

    # ReportLab is CPU-bound: keep it off the event loop.
    content = await asyncio.to_thread(
        generate_pdf_bytes,
        case_id=case.id,
        case_type=case.case_type or "Civil",
        sections=case.draft.sections,
    )

    is_pdf = content[:4] == b"%PDF"
    media_type = "application/pdf" if is_pdf else "text/html"
    # Sanitize case title for filename (remove special chars, limit length)
    safe_title = "".join(c for c in case.title if c.isalnum() or c in (" ", "-", "_")).strip()
    safe_title = safe_title.replace(" ", "_")[:50] or "draft"
    filename = (
        f"legal_draft_{safe_title}.pdf"
        if is_pdf
        else f"legal_draft_{safe_title}.html"
    )

    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.delete("/{case_id}", status_code=204)
async def delete_case(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = CaseService(db)
    deleted = await service.delete_case(case_id, current_user)
    if not deleted:
        raise HTTPException(status_code=404, detail="Case not found")


async def _case_status(case_id: str):
    """Current status using a short-lived session (never held open while streaming)."""
    from app.db.postgres import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        return (
            await session.execute(select(Case.status).where(Case.id == case_id))
        ).scalar_one_or_none()


@router.get("/{case_id}/progress")
async def stream_progress(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from app.db.redis_client import get_redis

    service = CaseService(db)
    case = await service.get_case(case_id, current_user)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    initial_status = case.status
    channel = f"progress:{case_id}"

    async def event_generator():
        # Already finished: nothing will ever be published, so answer immediately instead of hanging.
        if initial_status in TERMINAL_STATUSES:
            yield f"data: {initial_status}\n\n"
            return

        loop = asyncio.get_running_loop()
        deadline = loop.time() + SSE_MAX_SECONDS
        pubsub = get_redis().pubsub()
        await pubsub.subscribe(channel)
        try:
            while loop.time() < deadline:
                msg = await pubsub.get_message(
                    ignore_subscribe_messages=True, timeout=SSE_POLL_SECONDS
                )
                if msg:
                    data = msg.get("data", "")
                    yield f"data: {data}\n\n"
                    if data in TERMINAL_STATUSES:
                        return
                    continue
                # Quiet period: re-check the database in case the final event was published
                # before we subscribed (or the processing task died).
                status = await _case_status(case_id)
                if status is None or status in TERMINAL_STATUSES:
                    yield f"data: {status or 'failed'}\n\n"
                    return
                yield ": keep-alive\n\n"
        finally:
            await pubsub.unsubscribe(channel)
            closer = getattr(pubsub, "aclose", None) or pubsub.close
            await closer()

    return StreamingResponse(event_generator(), media_type="text/event-stream")