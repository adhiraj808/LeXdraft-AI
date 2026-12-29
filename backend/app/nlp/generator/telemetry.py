"""Records every AI call (which engine, how it ended, how long it took).

The generators run deep inside the pipeline and know nothing about the database, so they only append
to a list. Whoever started the work (case_service, advice_service) opens the list with
``collect_calls()`` and stores it for the admin panel.
"""

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any, Dict, Iterator, List, Literal, Optional

CallStatus = Literal[
    "ok",
    "offline",  # no connection to the provider
    "rate_limited",  # HTTP 429
    "error",  # any other failure, including a timeout
    "rejected",  # it answered, but with facts the user never gave
]


@dataclass
class AICall:
    engine: str  # cloud | local | template
    provider: str  # groq | hf | openai | local | template
    model: str
    status: CallStatus
    latency_ms: int = 0
    tokens: Optional[int] = None


@dataclass
class CallLog:
    calls: List[AICall] = field(default_factory=list)
    # provider -> quota reported in its response headers
    quotas: Dict[str, Dict[str, Any]] = field(default_factory=dict)


_log: ContextVar[Optional[CallLog]] = ContextVar("ai_call_log", default=None)


@contextmanager
def collect_calls() -> Iterator[CallLog]:
    log = CallLog()
    token = _log.set(log)
    try:
        yield log
    finally:
        _log.reset(token)


def record_call(call: AICall) -> None:
    log = _log.get()
    if log is not None:
        log.calls.append(call)


def record_quota(provider: str, quota: Dict[str, Any]) -> None:
    log = _log.get()
    if log is not None:
        log.quotas[provider] = quota
