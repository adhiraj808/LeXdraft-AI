"""Download the models the app uses.

    cd backend
    python ../scripts/download_models.py              # spaCy only
    python ../scripts/download_models.py --with-llm   # also the offline model, 3.1 GB

The offline model needs requirements-local-llm.txt too.
"""

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

import httpx

MODELS = Path(__file__).resolve().parent.parent / "backend" / ".cache" / "models"
OFFLINE_MODEL = "gemma-4-E2B-it-Q4_K_M.gguf"
OFFLINE_MODEL_URL = f"https://huggingface.co/unsloth/gemma-4-E2B-it-GGUF/resolve/main/{OFFLINE_MODEL}"
OFFLINE_MODEL_SHA256 = "740185b21d22ceb83a11c3aa62ad5842ef32c70f6096d756bbee85a1e4ec34b8"


def download_offline_model() -> None:
    target = MODELS / OFFLINE_MODEL
    if target.exists():
        print(f"Already there: {target}")
        return
    MODELS.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    digest, done = hashlib.sha256(), 0
    with httpx.stream("GET", OFFLINE_MODEL_URL, follow_redirects=True, timeout=60) as response, open(part, "wb") as file:
        response.raise_for_status()
        total = int(response.headers.get("content-length", 0))
        for chunk in response.iter_bytes(1 << 20):
            file.write(chunk)
            digest.update(chunk)
            done += len(chunk)
            print(f"\r{done / 1e9:.2f} of {total / 1e9:.2f} GB", end="", flush=True)
    print()
    if digest.hexdigest() != OFFLINE_MODEL_SHA256:
        part.unlink()
        sys.exit("The file is damaged or was changed by its publisher. Nothing was installed.")
    part.replace(target)
    print(f"Ready: {target}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--with-llm", action="store_true", help="also download the offline model (3.1 GB)")
    args = parser.parse_args()

    subprocess.run([sys.executable, "-m", "spacy", "download", "en_core_web_sm"], check=True)
    if args.with_llm:
        download_offline_model()


if __name__ == "__main__":
    main()
