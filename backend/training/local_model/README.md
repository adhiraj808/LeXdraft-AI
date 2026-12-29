# Our own small model

When there is no internet, LexDraft words the facts and the prayer of a draft, and answers legal questions, with a
model on this computer. By default that is Gemma 4 E2B, used as Google published it. This folder makes the smaller
alternative: Qwen3-1.7B (Apache-2.0), fine-tuned here and stored as one 4-bit GGUF file of 1.3 GB.

It is twice as fast and less than half as big on disk (memory is about the same), but only its English can be trusted.
So the app asks it for English drafts from English facts and for English answers to questions the law notes cover. Everything else goes to the template. To use it:
`GGUF_MODEL_PATH=.cache/models/legal-qwen3-1.7b.Q4_K_M.gguf` in `.env`.

## What it learns

`build_dataset.py` writes the training examples itself, from

- 15 kinds of dispute (`scenarios.py`), told in English, Hindi and Hinglish, with random names, amounts, dates, places
  and the spelling mistakes people make in Hinglish, and
- the app's checked law notes (`app/nlp/advice_knowledge.py`) with questions about them (`questions.py`), including
  questions the notes do not cover and requests for forged evidence, where the right answer is to say so.

The prompts are imported from the app, so the model practises exactly what it will be asked. Every target text must pass
the app's own check: nothing the client did not say, no amount or date left out, the right language.

`datasets/legal-dataset2` (IndicLegalQA) is not used on purpose. It holds questions about particular judgments; a model this small
would learn to make up case names, which is the one thing a draft must never contain.

## Training it again

An NVIDIA GPU with 4 GB is enough; the last run took 1 h 29 min on an RTX 3050 laptop. Run everything from `backend/`.

```powershell
# 1. Data, with the backend's own environment
.\venv\Scripts\python training\local_model\build_dataset.py --out C:\lexdraft-model\data

# 2. A separate environment for training
python -m venv C:\lexdraft-model\venv
C:\lexdraft-model\venv\Scripts\pip install torch --index-url https://download.pytorch.org/whl/cu132
C:\lexdraft-model\venv\Scripts\pip install -r training\local_model\requirements.txt
C:\lexdraft-model\venv\Scripts\hf download Qwen/Qwen3-1.7B --local-dir C:\lexdraft-model\qwen3-1.7b

# 3. Train. If it is interrupted, the same command goes on from the last checkpoint.
C:\lexdraft-model\venv\Scripts\python training\local_model\train.py --base C:\lexdraft-model\qwen3-1.7b --data C:\lexdraft-model\data --out C:\lexdraft-model\run

# 4. Make the file the app loads
git clone --depth 1 https://github.com/ggml-org/llama.cpp C:\lexdraft-model\llama.cpp
C:\lexdraft-model\venv\Scripts\python training\local_model\export_gguf.py --base C:\lexdraft-model\qwen3-1.7b --adapter C:\lexdraft-model\run\adapter --llama-cpp C:\lexdraft-model\llama.cpp --out .cache\models\legal-qwen3-1.7b.Q4_K_M.gguf
```

After changing `scenarios.py`, `questions.py`, the law notes or the prompts, build the data and train again.

## How good it is

`evaluate.py` gives a model 60 prompts whose five kinds of dispute were never in the training data, and applies the
check the app itself uses:

```powershell
.\venv\Scripts\python training\local_model\evaluate.py --data C:\lexdraft-model\data <model.gguf> [<another.gguf>]
```

| Model | Passed | Time per text (8 threads) |
|---|---|---|
| Qwen3-1.7B as published | 8 of 60 | |
| Qwen3-1.7B fine-tuned here | 49 of 60 | 5 s |
| Gemma 4 E2B as published, with the prompts for cloud models and one retry | 57 of 60 | 11 s, two at a time |

Read these numbers with care:

- The check cannot see a wrong meaning. Reading all 60 answers of the fine-tuned model showed that nearly all English
  drafts from English facts were right, but that it often got the story wrong when the facts were in Hindi or Hinglish,
  and that only about 5 of its 30 Hindi texts were usable. Training taught it the form, not the language.
- Reading Gemma's answers showed the right meaning in both languages, apart from small slips (an odd word, "his" for
  "her").
- Some rules of the check were written after reading these answers. A new set of stories would be a fairer test.

All 60 prompts with the answers of both models are in
[docs/proof/model-comparison.md](../../../docs/proof/model-comparison.md).

A text that fails the check is never shown: the draft then quotes the client's own words in the template. The check
refuses a text that

- adds an amount, a date, a section, a bank, a notice or another thing the client did not mention,
- leaves out an amount or a date the client gave,
- is in the wrong language, or keeps Hinglish words in an English draft,
- speaks as the client ("my father") instead of about the Plaintiff, or repeats itself, or
- asks the court for more than the client asked for, forgets the interest, that something should be removed or that
  someone should be punished, or gives the thing to the wrong side.

It cannot tell whether a sentence got the story slightly wrong, so a person must still read the draft.
