# Third-party notices

The code of this project is under the [MIT license](LICENSE.md). It uses the following work of others, which keeps its
own license.

## In this repository

**Noto Serif Devanagari** (`backend/app/assets/fonts/`), Copyright 2022 The Noto Project Authors
(https://github.com/notofonts/devanagari). SIL Open Font License 1.1, full text in
[`backend/app/assets/fonts/OFL.txt`](backend/app/assets/fonts/OFL.txt). It is used for the Hindi PDFs.

## AI models

No model file is in this repository. These licenses apply to anyone who downloads or passes on the files.

| Model | Made by | License | Changed by us |
|---|---|---|---|
| [Gemma 4 E2B](https://huggingface.co/unsloth/gemma-4-E2B-it-GGUF) (`gemma-4-E2B-it-Q4_K_M.gguf`) | Google, converted to GGUF by Unsloth | [Apache-2.0](https://ai.google.dev/gemma/docs/gemma_4_license) | no |
| [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B) (base of `legal-qwen3-1.7b.Q4_K_M.gguf`) | Qwen team, Alibaba Cloud | [Apache-2.0](https://huggingface.co/Qwen/Qwen3-1.7B/blob/main/LICENSE) | **yes**: fine-tuned on examples made for this project, then converted to 4-bit GGUF |
| en_core_web_sm | Explosion | MIT | no |

Whoever passes on `legal-qwen3-1.7b.Q4_K_M.gguf` has to include the Apache-2.0 license text and say that the model was
changed.

## Backend libraries

Installed by `pip`, not part of this repository.

| License | Libraries |
|---|---|
| MIT | FastAPI, SQLAlchemy, Alembic, Pydantic, pydantic-settings, python-jose, redis, arq, slowapi, spaCy, llama-cpp-python, PyYAML, gunicorn |
| BSD | Uvicorn, HTTPX, ReportLab |
| Apache-2.0 | asyncpg, bcrypt, google-auth, uharfbuzz, ChromaDB (optional) |
| LGPL with exceptions | psycopg2-binary, used unchanged for the database migrations |

## Frontend libraries

Installed by `npm`; the ones marked "in the app" become part of the built website.

| License | Libraries |
|---|---|
| MIT | React, React DOM, React Router, Axios, React Hot Toast (in the app); Vite and its React plugin (build only) |
| ISC | Lucide icons (in the app) |
| OFL-1.1 | Cormorant Garamond, DM Sans, DM Mono, Noto Sans Devanagari, from Fontsource (in the app) |
| MPL-2.0 | Lightning CSS (build only, used unchanged) |

The tables name the direct dependencies. The libraries they use in turn are listed, with their licenses, in
`frontend/package-lock.json` and by `pip show <name>`.
