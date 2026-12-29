"""Rate limiter configuration (slowapi).

Design:
  * ONE limiter. Endpoints without their own ``@limiter.limit(...)`` get a generous
    default (RATE_LIMIT_DEFAULT); expensive or abuse-prone endpoints (login, LLM
    calls) declare a stricter limit explicitly.
  * Authenticated requests are counted per user, everything else per client IP.
    Behind a reverse proxy (nginx, AWS ALB) run uvicorn with ``--proxy-headers`` and
    ``FORWARDED_ALLOW_IPS`` set to the proxy address so ``request.client`` is the
    real client and not the proxy.
  * Health checks are exempted with ``@limiter.exempt`` on the route.
"""

import logging
import re
import time
from collections import Counter, deque
from datetime import datetime, timezone
from typing import Any, Deque, Dict

from limits import parse_many
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.core.config import settings

logger = logging.getLogger(__name__)


def get_client_ip(request: Request) -> str:
    client = request.client
    return client.host if client and client.host else "unknown"


def rate_limit_key(request: Request) -> str:
    """Per-user bucket once the user is authenticated, per-IP otherwise."""
    user_id = getattr(request.state, "user_id", None)
    if user_id:
        return f"user:{user_id}"
    return f"ip:{get_client_ip(request)}"


def _validate_limits() -> None:
    """Fail at startup (not on the first request) if a limit string is malformed."""
    for name in (
        "RATE_LIMIT_DEFAULT",
        "RATE_LIMIT_AUTH",
        "RATE_LIMIT_DRAFTS",
        "RATE_LIMIT_QA",
        "RATE_LIMIT_PUBLIC_QA",
    ):
        value = getattr(settings, name)
        try:
            parse_many(value)
        except ValueError as exc:
            raise RuntimeError(
                f"{name}={value!r} is not a valid rate limit (example: '10/minute')"
            ) from exc


_validate_limits()

limiter = Limiter(
    key_func=rate_limit_key,
    default_limits=[settings.RATE_LIMIT_DEFAULT],
    storage_uri=settings.RATE_LIMIT_STORAGE_URI,
    # Header injection requires every endpoint to accept a `response` parameter or
    # return a Response object; it is not worth the fragility here.
    headers_enabled=False,
    # If the storage backend (Redis) is down, let requests through instead of failing them.
    swallow_errors=True,
)

# Endpoints that share one allowance. Without a shared scope slowapi counts per URL, so every
# case would get its own "25 drafts" for regenerating sections.
draft_limit = limiter.shared_limit(settings.RATE_LIMIT_DRAFTS, scope="drafts")
advice_limit = limiter.shared_limit(settings.RATE_LIMIT_QA, scope="advice")

RULES = {
    "drafts": settings.RATE_LIMIT_DRAFTS,
    "advice": settings.RATE_LIMIT_QA,
    "auth": settings.RATE_LIMIT_AUTH,
    "other": settings.RATE_LIMIT_DEFAULT,
}


def current_usage(rule: str, user_id: str) -> Dict[str, Any]:
    """How much of a shared allowance a user has used in the current window."""
    item = parse_many(RULES[rule])[0]
    window = limiter.limiter.get_window_stats(item, f"user:{user_id}", rule)
    used = item.amount - window.remaining
    return {
        "limit": item.amount,
        "used": used,
        "window_seconds": item.get_expiry(),
        "resets_in_seconds": max(0, round(window.reset_time - time.time())) if used else 0,
    }


class BlockLog:
    """Requests refused with 429 since this server started: a count per rule and the latest ones."""

    def __init__(self) -> None:
        self.started_at = datetime.now(timezone.utc)
        self.counts: Counter = Counter()
        self.recent: Deque[Dict[str, Any]] = deque(maxlen=20)

    def add(self, request: Request, rule: str) -> None:
        self.counts[rule] += 1
        self.recent.appendleft(
            {
                "at": datetime.now(timezone.utc).isoformat(),
                "rule": rule,
                "path": request.url.path,
                "user_id": getattr(request.state, "user_id", None),
                "ip": get_client_ip(request),
            }
        )


block_log = BlockLog()


def _in_words(limit: str) -> str:
    """'25/15minutes' -> '25 per 15 minutes'."""
    return re.sub(r"(\d)([a-z])", r"\1 \2", limit.replace("/", " per "))


async def rate_limit_exceeded(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    """429 with a message people can act on and a Retry-After header."""
    rule = getattr(exc.limit, "scope", "")
    if rule not in RULES:
        rule = "auth" if "/auth/" in request.url.path else "other"
    block_log.add(request, rule)
    wait = 60
    hit = getattr(request.state, "view_rate_limit", None)
    if hit:
        item, args = hit
        wait = max(1, round(limiter.limiter.get_window_stats(item, *args).reset_time - time.time()))
    minutes = -(-wait // 60)
    detail = f"Limit reached ({_in_words(RULES[rule])}). Try again in {minutes} minute{'s' if minutes != 1 else ''}."
    return JSONResponse({"detail": detail}, status_code=429, headers={"Retry-After": str(wait)})

