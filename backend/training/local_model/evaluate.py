"""Compares model files on prompts whose scenarios were never used in training.

    python evaluate.py --data <folder of build_dataset.py> <a.gguf> [<b.gguf> ...]     (run with the backend's venv)

A text counts as usable when it passes the same check the app applies before it shows a model's text:
right language, nothing the client did not say, no amount or date left out.
"""

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_dataset import problems_of
from chatml import chatml
from llama_cpp import Llama


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("models", nargs="+", type=Path)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--threads", type=int)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    tests = [json.loads(line) for line in (args.data / "test.jsonl").read_text(encoding="utf-8").splitlines()]

    for path in args.models:
        model = Llama(model_path=str(path), n_ctx=4096, n_threads=args.threads, verbose=False)
        total, usable, started, answers = Counter(), Counter(), time.monotonic(), []
        for example in tests:
            choice = model.create_completion(
                chatml(example["messages"]), stop=["<|im_end|>", "<|im_start|>"], max_tokens=1024, temperature=0.2, top_p=0.9, seed=7
            )["choices"][0]
            problems = problems_of(example, choice["text"])
            if choice["finish_reason"] != "stop":
                problems.append("it does not end")
            group = f"{example['task']:7} {example['spoken']:9}-> {example['language']}"
            total[group] += 1
            usable[group] += not problems
            answers.append({"group": group, "facts": example["user_text"], "text": choice["text"], "problems": problems})
        print(f"\n{path.name}: {usable.total()} of {total.total()} usable, {(time.monotonic() - started) / len(tests):.1f} s each")
        for group in sorted(total):
            print(f"  {group}  {usable[group]}/{total[group]}")
        out = args.data / f"answers-{path.stem}.jsonl"
        out.write_text("\n".join(json.dumps(a, ensure_ascii=False) for a in answers), encoding="utf-8")


if __name__ == "__main__":
    main()
