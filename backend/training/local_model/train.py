"""QLoRA fine-tuning of the offline model on a 4 GB laptop GPU. Needs the packages in requirements.txt here.

    python train.py --base <Qwen3-1.7B folder> --data <folder of build_dataset.py> --out <folder>

Writes the LoRA adapter to <out>/adapter. Continues from the last checkpoint if it was interrupted.
export_gguf.py turns the adapter into the model file the app loads.
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Everything is local. Without the first line transformers downloads extra kernels (code) and runs them.
os.environ["USE_HUB_KERNELS"] = "NO"
os.environ["HF_HUB_OFFLINE"] = "1"

import torch
from datasets import Dataset
from peft import LoraConfig
from transformers import AutoTokenizer, BitsAndBytesConfig
from trl import SFTConfig, SFTTrainer

sys.path.insert(0, str(Path(__file__).resolve().parent))

from chatml import chatml

MAX_TOKENS = 1024


def load_rows(path: Path, tokenizer) -> Dataset:
    rows = []
    skipped = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        example = json.loads(line)
        row = {"prompt": chatml(example["messages"]), "completion": example["target"] + "<|im_end|>"}
        if len(tokenizer(row["prompt"] + row["completion"])["input_ids"]) > MAX_TOKENS:
            skipped += 1  # a cut-off target would teach the model to stop in the middle
            continue
        rows.append(row)
    print(f"{len(rows)} examples, {skipped} too long", flush=True)
    return Dataset.from_list(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--epochs", type=float, default=2.0)
    parser.add_argument("--max-steps", type=int, default=-1, help="stop early, to try the setup")
    args = parser.parse_args()

    tokenizer = AutoTokenizer.from_pretrained(args.base)
    trainer = SFTTrainer(
        model=str(args.base),
        args=SFTConfig(
            output_dir=str(args.out / "checkpoints"),
            num_train_epochs=args.epochs,
            max_steps=args.max_steps,
            per_device_train_batch_size=1,
            gradient_accumulation_steps=8,
            gradient_checkpointing=True,
            learning_rate=1e-4,
            lr_scheduler_type="cosine",
            warmup_steps=10,
            bf16=True,
            optim="adamw_8bit",
            max_length=MAX_TOKENS,
            loss_type="nll",
            logging_steps=10,
            save_steps=50,
            save_total_limit=1,
            report_to="none",
            seed=7,
            model_init_kwargs={"dtype": torch.bfloat16},
        ),
        train_dataset=load_rows(args.data / "train.jsonl", tokenizer),
        processing_class=tokenizer,
        quantization_config=BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16,
        ),
        peft_config=LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, target_modules="all-linear", task_type="CAUSAL_LM"),
    )
    checkpoints = list((args.out / "checkpoints").glob("checkpoint-*"))
    result = trainer.train(resume_from_checkpoint=bool(checkpoints))
    print(result.metrics, f"peak GPU memory {torch.cuda.max_memory_allocated() / 2**30:.2f} GB", flush=True)
    trainer.save_model(str(args.out / "adapter"))


if __name__ == "__main__":
    main()
