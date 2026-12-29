"""Turns the trained adapter into the one file the app loads (GGUF, 4-bit).

    python export_gguf.py --base <Qwen3-1.7B folder> --adapter <out>/adapter --llama-cpp <llama.cpp checkout>
                          --out ../../.cache/models/legal-qwen3-1.7b.Q4_K_M.gguf

Leave --adapter out to convert the untrained model, which evaluate.py compares against.
Works in small pieces: 4 GB of free memory and 8 GB of free disk are enough.
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, Iterator, Tuple

import torch
from safetensors import safe_open
from safetensors.torch import save_file

SHARD_BYTES = 400 * 2**20


def lora_deltas(adapter: Path) -> Dict[str, Tuple[torch.Tensor, torch.Tensor, float]]:
    """{base weight name: (A, B, scale)}"""
    config = json.loads((adapter / "adapter_config.json").read_text(encoding="utf-8"))
    scale = config["lora_alpha"] / config["r"]
    pairs: Dict[str, Dict[str, torch.Tensor]] = {}
    with safe_open(adapter / "adapter_model.safetensors", "pt") as tensors:
        for key in tensors.keys():
            name, _, side = key.removeprefix("base_model.model.").partition(".lora_")
            pairs.setdefault(f"{name}.weight", {})[side[0]] = tensors.get_tensor(key)
    return {name: (pair["A"], pair["B"], scale) for name, pair in pairs.items()}


def stored_tensors(file: Path) -> Iterator[Tuple[str, torch.Tensor]]:
    """Reads one tensor at a time. safe_open maps the whole file, which Windows refuses when memory is short."""
    types = {"BF16": torch.bfloat16, "F16": torch.float16, "F32": torch.float32}
    with file.open("rb") as handle:
        header = json.loads(handle.read(int.from_bytes(handle.read(8), "little")))
        start = handle.tell()
        for name, info in header.items():
            if name == "__metadata__":
                continue
            begin, end = info["data_offsets"]
            handle.seek(start + begin)
            data = bytearray(handle.read(end - begin))
            yield name, torch.frombuffer(data, dtype=types[info["dtype"]]).reshape(info["shape"])


def merged(base: Path, deltas: Dict) -> Iterator[Tuple[str, torch.Tensor]]:
    left = set(deltas)
    for file in sorted(base.glob("*.safetensors")):
        for name, weight in stored_tensors(file):
            if name in deltas:
                a, b, scale = deltas[name]
                weight = (weight.float() + scale * (b.float() @ a.float())).to(weight.dtype)
                left.discard(name)
            yield name, weight
    if left:
        raise SystemExit(f"The adapter does not belong to this base model: {sorted(left)[:3]}")


def write_model(base: Path, deltas: Dict, folder: Path) -> None:
    for file in base.iterdir():
        if file.is_file() and file.suffix in (".json", ".txt", ".jinja") and not file.name.endswith("index.json"):
            shutil.copy(file, folder)
    shard: Dict[str, torch.Tensor] = {}
    names: Dict[str, str] = {}
    size = count = 0

    def flush() -> None:
        nonlocal size, count
        if shard:
            count += 1
            file = f"part-{count:03d}.safetensors"
            save_file(shard, folder / file, metadata={"format": "pt"})
            names.update(dict.fromkeys(shard, file))
            shard.clear()
            size = 0

    for name, weight in merged(base, deltas):
        shard[name] = weight.contiguous()
        size += weight.nbytes
        if size > SHARD_BYTES:
            flush()
    flush()
    index = {"metadata": {}, "weight_map": names}
    (folder / "model.safetensors.index.json").write_text(json.dumps(index), encoding="utf-8")


def quantize(source: Path, target: Path) -> None:
    import llama_cpp

    params = llama_cpp.llama_model_quantize_default_params()
    params.ftype = llama_cpp.LLAMA_FTYPE_MOSTLY_Q4_K_M
    if llama_cpp.llama_model_quantize(str(source).encode(), str(target).encode(), params) != 0:
        raise SystemExit("Quantizing failed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--adapter", type=Path)
    parser.add_argument("--llama-cpp", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp:
        folder = Path(temp) / "merged"
        folder.mkdir()
        write_model(args.base, lora_deltas(args.adapter) if args.adapter else {}, folder)
        full = Path(temp) / "full.gguf"
        convert = args.llama_cpp / "convert_hf_to_gguf.py"
        subprocess.run([sys.executable, str(convert), str(folder), "--outfile", str(full), "--outtype", "f16"], check=True)  # noqa: S603
        partial = args.out.with_suffix(".partial")
        quantize(full, partial)
        partial.replace(args.out)  # the app never sees a half-written model
    print(f"{args.out} ({args.out.stat().st_size / 2**20:.0f} MB)")


if __name__ == "__main__":
    main()
