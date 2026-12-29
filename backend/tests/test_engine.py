"""Internet -> cloud, no internet -> local model, neither -> template. Something is always written."""

from unittest.mock import AsyncMock

import httpx
import pytest

from app.core.config import settings
from app.nlp.generator.engine import EngineChoice, WritingEngine
from app.nlp.generator.telemetry import collect_calls

MESSAGES = [{"role": "user", "content": "hello"}]


@pytest.fixture
def engine(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "test-key")
    return WritingEngine()


def answer_with(monkeypatch, handler):
    """Put a fake server behind the real HTTP client."""

    async def handle(self, request):
        return handler(request)

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", handle)


def reply(text, **headers):
    return httpx.Response(200, json={"choices": [{"message": {"content": text}}], "usage": {"total_tokens": 7}}, headers=headers)


async def test_cloud_answers_when_there_is_internet(engine, monkeypatch):
    answer_with(monkeypatch, lambda request: reply("Cloud text"))
    written = await engine.write(MESSAGES, max_tokens=10)
    assert (written.text, written.source) == ("Cloud text", f"groq:{settings.GROQ_MODEL}")


async def test_local_model_answers_without_internet(engine, monkeypatch):
    def no_internet(request):
        raise httpx.ConnectError("no route")

    answer_with(monkeypatch, no_internet)
    monkeypatch.setattr(engine.local, "call", AsyncMock(return_value="Local text"))
    with collect_calls() as log:
        written = await engine.write(MESSAGES, max_tokens=10)
    assert written.text == "Local text"
    assert written.source.startswith("local:")
    assert log.calls[0].status == "offline"
    assert engine.why_not_cloud(EngineChoice()) == "offline"


async def test_nobody_answers(engine, monkeypatch):
    answer_with(monkeypatch, lambda request: httpx.Response(500))
    assert await engine.write(MESSAGES, max_tokens=10) is None
    assert engine.why_not_cloud(EngineChoice()) == "error"


async def test_local_choice_sends_nothing_over_the_internet(engine, monkeypatch):
    def leak(request):
        raise AssertionError("the text left this computer")

    answer_with(monkeypatch, leak)
    monkeypatch.setattr(engine.local, "call", AsyncMock(return_value="Local text"))
    assert (await engine.write(MESSAGES, max_tokens=10, choice=EngineChoice("local"))).text == "Local text"


async def test_an_invented_fact_gets_one_more_try(engine, monkeypatch):
    texts = iter(["Paid through the bank", "Paid"])
    bodies = []

    def server(request):
        bodies.append(request.content.decode())
        return reply(next(texts))

    answer_with(monkeypatch, server)
    written = await engine.write(MESSAGES, max_tokens=10, check=lambda t: ["it adds a bank"] if "bank" in t else [])
    assert written.text == "Paid"
    assert "it adds a bank" in bodies[1]


async def test_a_text_that_keeps_inventing_is_not_used(engine, monkeypatch):
    answer_with(monkeypatch, lambda request: reply("Paid through the bank"))
    with collect_calls() as log:
        assert await engine.write(MESSAGES, max_tokens=10, check=lambda t: ["it adds a bank"]) is None
    assert "rejected" in [call.status for call in log.calls]


async def test_quota_headers_are_kept(engine, monkeypatch):
    headers = {"x-ratelimit-limit-requests": "100", "x-ratelimit-remaining-requests": "99"}
    answer_with(monkeypatch, lambda request: reply("Text", **headers))
    with collect_calls() as log:
        await engine.write(MESSAGES, max_tokens=10)
    assert log.calls[0].tokens == 7
    assert "groq" in log.quotas


def test_the_model_is_trained_on_the_prompt_format_the_app_uses():
    from app.nlp.generator.local import _chatml
    from training.local_model.chatml import chatml

    messages = [{"role": "system", "content": "Rules"}, {"role": "user", "content": "किराया वापस चाहिए"}]
    assert chatml(messages) == _chatml(messages)


async def test_a_llama_build_for_another_processor_is_not_loaded(engine, monkeypatch, tmp_path):
    from app.nlp.generator import local

    model = tmp_path / "model.gguf"
    model.write_bytes(b"GGUF")
    monkeypatch.setattr(settings, "GGUF_MODEL_PATH", str(model))
    monkeypatch.setattr(settings, "ENABLE_LOCAL_LLM", True)
    monkeypatch.setattr(local.importlib.util, "find_spec", lambda name: object())
    monkeypatch.setattr(local, "_library_runs_here", lambda: False)
    assert engine.local.is_available()
    assert await engine.local.call(MESSAGES, max_tokens=10) is None
    assert "processor" in engine.local.problem()


async def test_a_local_model_that_crashes_is_loaded_again_next_time(engine, monkeypatch):
    class OutOfMemory:
        metadata = {"tokenizer.chat_template": "<|im_start|>"}

        def create_completion(self, *args, **kwargs):
            raise OSError("Windows Error 0xe06d7363")

    monkeypatch.setattr(engine.local, "is_available", lambda: True)
    engine.local._llama = OutOfMemory()
    assert await engine.write(MESSAGES, max_tokens=10, choice=EngineChoice(mode="local")) is None
    assert engine.local._llama is None


def _local_model(engine, monkeypatch, name, *answers):
    """A local model file called `name` that gives these answers; returns the requests it gets."""
    asked, replies = [], list(answers)

    async def call(messages, max_tokens):
        asked.append(messages)
        return replies.pop(0)

    monkeypatch.setattr(settings, "GGUF_MODEL_PATH", f".cache/models/{name}.gguf")
    monkeypatch.setattr(engine.local, "call", call)
    return asked


async def test_a_story_too_long_for_the_local_model_does_not_unload_it(engine, monkeypatch):
    class Small:
        metadata = {}

        def create_chat_completion(self, *args, **kwargs):
            raise ValueError("Requested tokens (9000) exceed context window of 8192")

    monkeypatch.setattr(engine.local, "is_available", lambda: True)
    engine.local._llama = model = Small()
    assert await engine.write(MESSAGES, max_tokens=10, choice=EngineChoice(mode="local")) is None
    assert engine.local._llama is model


async def test_the_local_model_gets_a_second_try_with_the_problems(engine, monkeypatch):
    asked = _local_model(engine, monkeypatch, "gemma-4-E2B-it-Q4_K_M", "He took a bank loan.", "He took a loan.")
    written = await engine.write(
        MESSAGES, max_tokens=10, choice=EngineChoice(mode="local"), check=lambda t: ["it adds a bank"] if "bank" in t else []
    )
    assert written.text == "He took a loan." and written.source == "local:gemma-4-E2B-it-Q4_K_M"
    assert "it adds a bank" in asked[1][-1]["content"]


async def test_the_small_trained_model_is_only_asked_in_english(engine, monkeypatch):
    asked = _local_model(engine, monkeypatch, "legal-qwen3-1.7b.Q4_K_M", "The Plaintiff paid.")
    own_words = [{"role": "user", "content": "the prompt it was trained on"}]
    options = {"max_tokens": 10, "choice": EngineChoice(mode="local"), "tuned_messages": own_words}
    assert await engine.write(MESSAGES, **options) is None
    assert asked == []
    assert (await engine.write(MESSAGES, **options, simple_english=True)).text == "The Plaintiff paid."
    assert asked == [own_words]
