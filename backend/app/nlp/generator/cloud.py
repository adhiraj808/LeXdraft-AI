"""Cloud LLM calls (Groq, Hugging Face, any OpenAI-compatible endpoint)."""

import asyncio
import logging
import re
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import httpx

from app.core.config import settings
from app.nlp.generator.telemetry import AICall, CallStatus, record_call, record_quota

logger = logging.getLogger(__name__)

Message = Dict[str, str]

# Order in which providers are tried in automatic mode.
PROVIDERS = ("groq", "hf", "openai")

# Without internet the connection fails at once or hangs; do not keep the user waiting for it.
CONNECT_TIMEOUT_SECONDS = 4.0
# A free-tier per-minute limit that clears this soon is worth waiting for once.
MAX_RATE_LIMIT_WAIT_SECONDS = 20.0

_DURATION_RE = re.compile(r"(\d+(?:\.\d+)?)(ms|d|h|m|s)")
_UNIT_SECONDS = {"ms": 0.001, "s": 1, "m": 60, "h": 3600, "d": 86400}


def parse_duration(value: Optional[str]) -> Optional[float]:
    """'2m59.56s' (Groq's reset headers) or '7' (Retry-After) -> seconds."""
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        parts = _DURATION_RE.findall(value)
        return sum(float(n) * _UNIT_SECONDS[unit] for n, unit in parts) if parts else None


def read_quota(headers: httpx.Headers) -> Dict[str, Any]:
    """The x-ratelimit-* headers. On Groq "requests" is counted per day and "tokens" per minute."""
    quota: Dict[str, Any] = {}
    for kind in ("requests", "tokens"):
        limit, remaining = headers.get(f"x-ratelimit-limit-{kind}"), headers.get(f"x-ratelimit-remaining-{kind}")
        if limit and remaining and limit.isdigit() and remaining.isdigit():
            quota[kind] = {
                "limit": int(limit),
                "remaining": int(remaining),
                "resets_in_seconds": parse_duration(headers.get(f"x-ratelimit-reset-{kind}")),
            }
    if quota:
        quota["seen_at"] = datetime.now(timezone.utc).isoformat()
    return quota


class CloudGenerator:
    """Calls one provider at a time and remembers which ones are failing."""

    def __init__(self) -> None:
        # provider -> (skip it until this monotonic time, why it failed)
        self._down: Dict[str, Tuple[float, CallStatus]] = {}

    # ── Provider configuration ───────────────────────────────────────────────
    @staticmethod
    def endpoint(provider: str) -> Tuple[str, str, str]:
        """(base URL, API key, default model)."""
        if provider == "groq":
            return "https://api.groq.com/openai/v1", settings.GROQ_API_KEY, settings.GROQ_MODEL
        if provider == "hf":
            return settings.HF_BASE_URL, settings.HF_API_TOKEN or settings.HUGGINGFACE_TOKEN, settings.HF_MODEL
        return settings.LLM_BASE_URL, settings.LLM_API_KEY, settings.LLM_MODEL

    @classmethod
    def configured(cls, provider: str) -> bool:
        return all(cls.endpoint(provider))

    def failure(self, provider: str) -> Optional[CallStatus]:
        """Why the provider is being skipped right now, or None when it may be tried."""
        until, status = self._down.get(provider, (0.0, "error"))
        return status if time.monotonic() < until else None

    def providers(self, first: str = "") -> List[str]:
        """Usable providers, `first` (the chosen one) in front."""
        order = sorted(PROVIDERS, key=lambda p: p != first)
        return [p for p in order if self.configured(p) and not self.failure(p)]

    # ── Calling ──────────────────────────────────────────────────────────────
    async def call(self, provider: str, messages: List[Message], max_tokens: int, model: str = "") -> Optional[str]:
        """One completion, or None on failure (the provider is then skipped for a while)."""
        base_url, key, default_model = self.endpoint(provider)
        model = model or default_model
        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": 0.2,
        }
        if provider == "groq" and model in ("openai/gpt-oss-20b", "openai/gpt-oss-120b"):
            # Hidden reasoning counts against max_tokens; drafting from given facts needs little of it.
            payload["reasoning_effort"] = "low"

        started = time.monotonic()
        status: CallStatus = "error"
        retry_after: Optional[float] = None
        tokens: Optional[int] = None
        text = ""
        try:
            timeout = httpx.Timeout(settings.LLM_TIMEOUT_SECONDS, connect=CONNECT_TIMEOUT_SECONDS)
            async with httpx.AsyncClient(timeout=timeout) as client:
                for attempt in range(2):
                    resp = await client.post(
                        f"{base_url.rstrip('/')}/chat/completions",
                        headers={"Authorization": f"Bearer {key}"},
                        json=payload,
                    )
                    quota = read_quota(resp.headers)
                    if quota:
                        record_quota(provider, quota)
                    if resp.status_code != 429:
                        break
                    retry_after = parse_duration(resp.headers.get("retry-after"))
                    if attempt or retry_after is None or retry_after > MAX_RATE_LIMIT_WAIT_SECONDS:
                        break
                    await asyncio.sleep(retry_after)
            if resp.status_code == 429:
                status = "rate_limited"
            elif resp.status_code == 200:
                body = resp.json()
                # Reasoning models can use up the budget on hidden thinking and return no content.
                text = (body["choices"][0]["message"].get("content") or "").strip()
                tokens = (body.get("usage") or {}).get("total_tokens")
                status = "ok" if text else "error"
            if status != "ok":
                # Status only: the body can quote the user's case.
                logger.warning(f"{provider} ({model}) returned HTTP {resp.status_code}, no text")
        except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
            status = "offline"
            logger.warning(f"{provider} is unreachable: {type(exc).__name__}")
        except Exception as exc:
            logger.warning(f"{provider} call failed: {type(exc).__name__}")

        record_call(
            AICall("cloud", provider, model, status, int((time.monotonic() - started) * 1000), tokens)
        )
        if status == "ok":
            self._down.pop(provider, None)
            return text
        cooldown = settings.LLM_FAILURE_COOLDOWN_SECONDS
        if status == "rate_limited" and retry_after:
            cooldown = max(cooldown, min(retry_after, 3600.0))
        self._down[provider] = (time.monotonic() + cooldown, status)
        return None
