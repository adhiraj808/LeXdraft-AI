"""Which engine writes drafts and answers: stored in the database, so the API and the worker agree."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.usage import AppSetting
from app.nlp.generator.cloud import PROVIDERS, CloudGenerator
from app.nlp.generator.engine import EngineChoice

AI_KEY = "ai"

BUILT_IN_ENGINES: List[Dict[str, str]] = [
    {"id": "auto", "label": "Automatic", "provider": "auto"},
    {"id": "groq", "label": "Groq", "provider": "groq"},
    {"id": "hf", "label": "Hugging Face", "provider": "hf"},
    {"id": "openai", "label": "Custom API", "provider": "openai"},
    {"id": "local", "label": "Local model", "provider": "local"},
    {"id": "template", "label": "Template only", "provider": "template"},
]
_BUILT_IN_IDS = {engine["id"] for engine in BUILT_IN_ENGINES}


@dataclass
class AISettings:
    enabled: bool = True
    engine: str = "auto"
    # Extra cloud models added by an admin: {"id": <model name at the provider>, "label", "provider"}
    models: List[Dict[str, str]] = field(default_factory=list)

    def engines(self) -> List[Dict[str, str]]:
        return [*BUILT_IN_ENGINES, *self.models]

    def has(self, engine_id: Optional[str]) -> bool:
        return any(engine["id"] == engine_id for engine in self.engines())

    def choice(self, engine_id: Optional[str] = None) -> EngineChoice:
        """Turn an engine id (or None for the default) into what the engine chain understands.

        An id that no longer exists, for example a removed model on an old case, means the default.
        """
        if not self.enabled:
            return EngineChoice("template")
        chosen = engine_id if engine_id and self.has(engine_id) else self.engine
        if chosen in ("local", "template"):
            return EngineChoice(chosen)  # type: ignore[arg-type]
        if chosen in PROVIDERS:
            return EngineChoice("auto", provider=chosen)
        extra = next((model for model in self.models if model["id"] == chosen), None)
        return EngineChoice("auto", extra["provider"], extra["id"]) if extra else EngineChoice()

    def public_engines(self) -> List[Dict[str, Any]]:
        """What the engine picker shows: only engines that are set up on this server."""
        from app.nlp.generator.engine import get_engine

        def ready(engine: Dict[str, str]) -> bool:
            if engine["provider"] in PROVIDERS:
                return CloudGenerator.configured(engine["provider"])
            return engine["id"] != "local" or get_engine().local.is_available()

        if not self.enabled:
            return [{"id": "template", "label": "Template only", "default": True}]
        return [
            {"id": e["id"], "label": e["label"], "default": e["id"] == self.engine} for e in self.engines() if ready(e)
        ]


async def load_ai_settings(db: AsyncSession) -> AISettings:
    row = await db.get(AppSetting, AI_KEY)
    if row:
        return AISettings(**row.value)
    engine = settings.MODEL_PROVIDER.strip().lower()
    return AISettings(engine=engine if engine in _BUILT_IN_IDS else "auto")


async def save_ai_settings(db: AsyncSession, value: AISettings) -> None:
    data = {"enabled": value.enabled, "engine": value.engine, "models": value.models}
    row = await db.get(AppSetting, AI_KEY)
    if row:
        row.value = data
    else:
        db.add(AppSetting(key=AI_KEY, value=data))
    await db.commit()


def is_built_in(engine_id: str) -> bool:
    return engine_id in _BUILT_IN_IDS
