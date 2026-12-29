"""Local GGUF model through llama-cpp-python: the engine that works without internet."""

import asyncio
import importlib.util
import logging
import os
import re
import subprocess
import sys
import threading
import time
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.nlp.generator.telemetry import AICall, record_call

logger = logging.getLogger(__name__)

_THINK_RE = re.compile(r"^\s*<think>.*?</think>\s*", re.DOTALL)


def _chatml(messages: List[Dict[str, str]]) -> str:
    """Prompt for Qwen models, with an empty "thinking" block so they answer at once."""
    turns = "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages)
    return f"{turns}<|im_start|>assistant\n<think>\n\n</think>\n\n"


def _library_runs_here() -> bool:
    """Whether the installed llama.cpp suits this processor.

    A build for a newer processor dies with an illegal instruction, which would take the whole server
    down with it. So it is tried in a process of its own first.
    """
    code = "import llama_cpp; llama_cpp.llama_print_system_info()"
    try:
        return subprocess.run([sys.executable, "-c", code], capture_output=True, timeout=120).returncode == 0  # noqa: S603
    except (OSError, subprocess.TimeoutExpired):
        return False


class LocalGenerator:
    """Loads the model on first use and runs one request at a time (llama.cpp is not re-entrant)."""

    def __init__(self) -> None:
        self._llama: Any = None
        self._load_problem = ""
        self._lock = threading.Lock()

    @property
    def model_path(self) -> str:
        return settings.resolve_backend_path(settings.GGUF_MODEL_PATH)

    @property
    def model_name(self) -> str:
        return os.path.splitext(os.path.basename(self.model_path))[0]

    @property
    def fine_tuned(self) -> bool:
        """The small model trained in training/local_model: it knows its own short prompts, and only English well."""
        return self.model_name.startswith("legal-qwen3")

    def problem(self) -> Optional[str]:
        """Why the local model cannot be used, in words an admin can act on. None when it can."""
        if not settings.ENABLE_LOCAL_LLM:
            return "Turned off by ENABLE_LOCAL_LLM=false in .env"
        if importlib.util.find_spec("llama_cpp") is None:
            return "The llama-cpp-python package is not installed (requirements-local-llm.txt)"
        if not os.path.exists(self.model_path):
            return f"Model file not found: {settings.GGUF_MODEL_PATH}"
        return self._load_problem or None

    def is_available(self) -> bool:
        return self.problem() is None

    def _load(self) -> bool:
        if self._llama is None and not self._load_problem:
            if not _library_runs_here():
                self._load_problem = "The installed llama-cpp-python does not run on this processor (see requirements-local-llm.txt)"
                logger.error(self._load_problem)
                return False
            try:
                from llama_cpp import Llama

                logger.info(f"Loading local model {self.model_name}...")
                self._llama = Llama(
                    model_path=self.model_path,
                    n_ctx=settings.GGUF_CONTEXT_WINDOW,
                    n_gpu_layers=settings.GGUF_GPU_LAYERS,
                    verbose=False,
                )
            except Exception as exc:
                self._load_problem = "The model file could not be loaded, see the server log"
                logger.error(f"Could not load the local model: {type(exc).__name__}: {exc}")
        return self._llama is not None

    def _run(self, messages: List[Dict[str, str]], max_tokens: int) -> Optional[str]:
        """Stream the answer so that a slow machine can be stopped at the time limit."""
        with self._lock:
            if not self._load():
                return None
            deadline = time.monotonic() + settings.LOCAL_LLM_TIMEOUT_SECONDS
            options: Dict[str, Any] = {"max_tokens": max_tokens, "temperature": 0.2, "top_p": 0.9, "stream": True}
            template = (self._llama.metadata or {}).get("tokenizer.chat_template", "")
            chunks: List[str] = []
            finished = False
            if "<|im_start|>" in template:
                stream = self._llama.create_completion(_chatml(messages), stop=["<|im_end|>", "<|im_start|>"], **options)
                for part in stream:
                    chunks.append(part["choices"][0]["text"])
                    finished = part["choices"][0]["finish_reason"] == "stop"
                    if time.monotonic() > deadline:
                        break
            else:
                for part in self._llama.create_chat_completion(messages, **options):
                    chunks.append(part["choices"][0]["delta"].get("content") or "")
                    finished = part["choices"][0]["finish_reason"] == "stop"
                    if time.monotonic() > deadline:
                        break
            text = _THINK_RE.sub("", "".join(chunks)).strip()
            # Half a sentence in a pleading is worse than the template's text.
            return text if finished and text else None

    async def call(self, messages: List[Dict[str, str]], max_tokens: int) -> Optional[str]:
        if not self.is_available():
            return None
        started = time.monotonic()
        try:
            text = await asyncio.to_thread(self._run, messages, max_tokens)
        except ValueError as exc:  # a very long story does not fit into GGUF_CONTEXT_WINDOW; the model is fine
            logger.warning(f"The local model could not take this request: {exc}")
            text = None
        except Exception as exc:
            logger.error(f"Local model failed: {type(exc).__name__}: {exc}")
            self._llama = None  # out of memory, for example: start the next answer with a freshly loaded model
            text = None
        latency = int((time.monotonic() - started) * 1000)
        record_call(AICall("local", "local", self.model_name, "ok" if text else "error", latency))
        return text
