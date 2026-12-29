"""The one place that decides which engine writes a text: cloud API, then local model, then nobody.

"Nobody" means the caller uses its own fixed text (a template for drafts, the knowledge base for
legal advice), which always works. Drafts and advice share this chain, so they behave the same when
the internet is down.
"""

from dataclasses import dataclass
from functools import lru_cache
from typing import Awaitable, Callable, Dict, List, Literal, Optional

from app.nlp.generator.cloud import PROVIDERS, CloudGenerator
from app.nlp.generator.local import LocalGenerator
from app.nlp.generator.telemetry import AICall, record_call

Message = Dict[str, str]
# Returns what is wrong with a text ([] = fine).
Check = Callable[[str], List[str]]


@dataclass(frozen=True)
class EngineChoice:
    """What the user or the admin asked for.

    auto      cloud -> local -> template, with `provider`/`model` tried first when given
    local     never send anything over the internet: local -> template
    template  no AI at all
    """

    mode: Literal["auto", "local", "template"] = "auto"
    provider: str = ""
    model: str = ""


@dataclass(frozen=True)
class Written:
    text: str
    source: str  # "groq:openai/gpt-oss-20b" or "local:gemma-4-E2B-it-Q4_K_M"


class WritingEngine:
    def __init__(self) -> None:
        self.cloud = CloudGenerator()
        self.local = LocalGenerator()

    async def write(
        self,
        messages: List[Message],
        *,
        max_tokens: int,
        choice: EngineChoice = EngineChoice(),
        check: Optional[Check] = None,
        tuned_messages: Optional[List[Message]] = None,
        simple_english: bool = False,
    ) -> Optional[Written]:
        """The first acceptable text, or None when no engine could produce one.

        `tuned_messages` is the same request in the words our own small model was trained on. That model
        gets the meaning wrong in Hindi and Hinglish, so it is only asked when `simple_english` is True.
        """
        if choice.mode == "template":
            return None

        if choice.mode == "auto":
            for provider in self.cloud.providers(first=choice.provider):
                model = choice.model if provider == choice.provider else ""
                text = await self._cloud(provider, model, messages, max_tokens, check)
                if text:
                    return Written(text, f"{provider}:{model or self.cloud.endpoint(provider)[2]}")

        name = self.local.model_name
        if not self.local.fine_tuned:
            text = await self._ask(lambda m: self.local.call(m, max_tokens), messages, check, AICall("local", "local", name, "rejected"))
        elif simple_english:
            text = await self.local.call(tuned_messages or messages, max_tokens)
            if text and check and check(text):
                record_call(AICall("local", "local", name, "rejected"))
                text = None
        else:
            return None
        return Written(text, f"local:{name}") if text else None

    async def _cloud(
        self, provider: str, model: str, messages: List[Message], max_tokens: int, check: Optional[Check]
    ) -> Optional[str]:
        rejected = AICall("cloud", provider, model or self.cloud.endpoint(provider)[2], "rejected")
        return await self._ask(lambda m: self.cloud.call(provider, m, max_tokens, model), messages, check, rejected)

    @staticmethod
    async def _ask(
        ask: Callable[[List[Message]], Awaitable[Optional[str]]], messages: List[Message], check: Optional[Check], rejected: AICall
    ) -> Optional[str]:
        """Ask once; if the answer contains things the user never said, ask once more without them."""
        text = await ask(messages)
        problems = check(text) if text and check else []
        if text and problems:
            feedback = (
                "Problems with your text: "
                + "; ".join(problems[:8])
                + ". Write it again without these problems. Output only the text."
            )
            retry = [*messages, {"role": "assistant", "content": text}, {"role": "user", "content": feedback}]
            text = await ask(retry)
            if text and check and check(text):
                record_call(rejected)
                return None
        return text

    def why_not_cloud(self, choice: EngineChoice) -> str:
        """Reason code for a text that no cloud provider wrote (shown next to the draft)."""
        if choice.mode != "auto":
            return "chosen"
        configured = [p for p in PROVIDERS if self.cloud.configured(p)]
        if not configured:
            return "not_configured"
        failures = [failure for p in configured if (failure := self.cloud.failure(p))]
        for status in ("offline", "rate_limited", "error"):
            if status in failures:
                return status
        return "rejected"


@lru_cache(maxsize=1)
def get_engine() -> WritingEngine:
    """One engine per process, so drafts and advice share the loaded local model and know what is down."""
    return WritingEngine()
