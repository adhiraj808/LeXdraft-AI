"""Arq worker for background case processing."""

import asyncio
import logging
import time
from typing import Set

from arq import create_pool
from arq.connections import RedisSettings

from app.core.config import settings
from app.db.postgres import AsyncSessionLocal
from app.services.case_service import CaseService

logger = logging.getLogger(__name__)

REDIS_SETTINGS = RedisSettings(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    username=settings.REDIS_USERNAME or None,
    password=settings.REDIS_PASSWORD or None,
    database=settings.REDIS_DB,
    ssl=settings.REDIS_SSL,
    conn_timeout=3,
    conn_retries=1,
)

# Redis connection pool for Arq
_arq_redis = None
# After a failed connection, draft in this process for a while before trying Redis again.
_retry_redis_at = 0.0
REDIS_RETRY_SECONDS = 60.0
# Keeps in-process drafting tasks from being garbage collected while they run.
_local_jobs: Set[asyncio.Task] = set()


async def get_arq_redis():
    """Get or create Arq Redis connection pool."""
    global _arq_redis
    if _arq_redis is None:
        _arq_redis = await create_pool(REDIS_SETTINGS)
    return _arq_redis


async def close_arq_redis():
    """Close Arq Redis connection pool."""
    global _arq_redis
    if _arq_redis:
        await _arq_redis.close(close_connection_pool=True)
        _arq_redis = None


async def process_case_job(ctx: dict, case_id: str) -> dict:
    """
    Arq job to process a case through the NLP pipeline.
    
    This replaces the in-process BackgroundTasks approach.
    """
    logger.info(f"Starting Arq job for case {case_id}")
    
    # Create a new database session for this job
    async with AsyncSessionLocal() as db:
        service = CaseService(db)
        try:
            nlp_pipeline = ctx.get("nlp_pipeline")
            if nlp_pipeline is None:
                from app.nlp.pipeline import get_nlp
                nlp_pipeline = await get_nlp()
            await service.process_case(case_id, nlp_pipeline)
            logger.info(f"Drafting job completed for case {case_id}")
            return {"status": "success", "case_id": case_id}
        except Exception as e:
            logger.error(f"Arq job failed for case {case_id}: {e}", exc_info=True)
            # The service will handle marking the case as failed
            await service.mark_case_failed(case_id)
            return {"status": "failed", "case_id": case_id, "error": str(e)}


async def enqueue_case_processing(case_id: str) -> str:
    """Hand a case to the Arq worker, or draft it in this process when there is no Redis.

    Returns the job ID.
    """
    global _retry_redis_at
    if settings.REDIS_ENABLED and time.monotonic() >= _retry_redis_at:
        try:
            redis = await get_arq_redis()
            job = await redis.enqueue_job("process_case_job", case_id)
            logger.info(f"Enqueued case {case_id} for processing, job_id={job.job_id}")
            return job.job_id
        except Exception as exc:
            if settings.REDIS_REQUIRED:
                raise
            _retry_redis_at = time.monotonic() + REDIS_RETRY_SECONDS
            logger.warning(f"No job queue ({type(exc).__name__}); drafting in this process instead.")
    task = asyncio.create_task(process_case_job({}, case_id))
    _local_jobs.add(task)
    task.add_done_callback(_local_jobs.discard)
    return f"local-{case_id}"


# Arq worker settings
class WorkerSettings:
    functions = [process_case_job]
    redis_settings = REDIS_SETTINGS
    # Process up to MAX_CONCURRENT_DRAFTS jobs concurrently
    max_jobs = settings.MAX_CONCURRENT_DRAFTS
    # Two texts per draft, each with up to two tries per cloud provider and two of the local model on a slow CPU
    job_timeout = 1200
    # Keep result for 1 hour
    keep_result = 3600
    # Health check interval
    health_check_interval = 30
    # Poll interval
    poll_interval = 1.0