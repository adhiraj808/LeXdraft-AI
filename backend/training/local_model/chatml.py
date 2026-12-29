"""The prompt format of the offline model. Must equal _chatml() in app/nlp/generator/local.py (tested)."""

from typing import Dict, List


def chatml(messages: List[Dict[str, str]]) -> str:
    turns = "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages)
    return f"{turns}<|im_start|>assistant\n<think>\n\n</think>\n\n"
