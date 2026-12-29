# LeXdraft-AI: legal case drafting

Tell it what happened, in English, Hindi or Hinglish, and it writes a formatted legal draft or answers a legal
question. A cloud AI writes when there is internet, a model on the same computer when there is not, and a fixed template
when neither works.

![A finished draft](docs/proof/screenshots/draft.png)

**[Does it work? Screenshots, sample drafts and test results](docs/PROOF.md)**

> The drafts and answers are a starting point, not legal advice from a lawyer. Have an advocate check a draft before
> it is filed.

## What it does

- **Drafts from plain words.** It finds the parties, dates, amounts and sections and works out the case type
  (Criminal, Civil, Family Law, Labour, Constitutional, Property Dispute).
- **Nothing the client did not say.** Every AI text is compared with the client's facts. If it mentions a bank, name,
  amount, date or section that the client never did, it is not used. Missing facts stay open as
  `[TO BE CONFIRMED: ...]`.
- **Always an answer.** Cloud AI (Groq, Hugging Face or any `/chat/completions` endpoint), then the local model
  (Gemma 4 E2B, or our own smaller fine-tuned Qwen3-1.7B), then the template.
- **Legal advice.** A question in plain words gets the law, the next steps and the helpline, from checked notes on
  15 topics.
- **English, Hindi and Hinglish.** Typed or spoken (voice typing needs Chrome or Edge and internet). Drafts and PDFs
  come in English or Hindi.
- **Admin panel.** Which engine is writing, the rate limits of the AI provider and of each user, usage per day, users,
  cases and AI settings.

## Built with

- **Backend:** FastAPI, SQLAlchemy 2 (async), Alembic, PostgreSQL 15, Redis 7 (optional), arq, spaCy, ReportLab
- **Frontend:** React 18, Vite 8, plain CSS, nginx
- **AI:** Groq, Hugging Face or any OpenAI-compatible API; llama.cpp for the local model; ChromaDB (optional)
- **CI:** GitHub Actions runs tests, ruff, mypy and both builds, and publishes the images to GHCR from `main`

[PROJECT-STACK.md](PROJECT-STACK.md) explains how the parts work together.

## Run it with Docker

You need Docker with Docker Compose.

```bash
git clone https://github.com/adhiraj808/LeXdraft-AI.git
cd LeXdraft-AI
cp .env.example .env
```

Edit `.env`: set `SECRET_KEY` (at least 32 characters), `POSTGRES_PASSWORD` and `REDIS_PASSWORD`. `GROQ_API_KEY` is
optional. Then:

```bash
docker compose up --build -d
curl http://localhost:8000/api/v1/health
```

| | Address |
|---|---|
| App | http://localhost:5173 |
| API documentation | http://localhost:8000/docs (off with `DOCS_ENABLED=false`) |
| Health | http://localhost:8000/api/v1/health |

This starts PostgreSQL, Redis, the backend, a worker that writes the drafts, and the frontend. The backend and the worker
may use up to 5 GB each, because the local model needs about 3.3 GB in each process that uses it. Without a local model,
set `APP_MEM_LIMIT=1g` in `.env`.

## Run it without Docker

You need Python 3.11 or newer, Node.js 20.19 or newer and PostgreSQL 15 or newer.
[docs/LOCAL-POSTGRES-PGADMIN.md](docs/LOCAL-POSTGRES-PGADMIN.md) shows how to create the database on Windows. Redis is
optional.

Backend, in Windows PowerShell:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn main:app --port 8000 --reload
```

The tables are created at the first start.

Frontend, in a second window:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

### Offline model

```powershell
cd backend
pip install -r requirements-local-llm.txt
python ..\scripts\download_models.py --with-llm
```

This downloads Gemma 4 E2B (3.1 GB) to `backend/.cache/models/`. Without a model file the app uses the template.

| `GGUF_MODEL_PATH` | Size | Memory | Writes offline |
|---|---|---|---|
| `.cache/models/gemma-4-E2B-it-Q4_K_M.gguf` (default) | 3.1 GB | about 3.3 GB | drafts and answers in English, Hindi and Hinglish |
| `.cache/models/legal-qwen3-1.7b.Q4_K_M.gguf` | 1.3 GB | about 3 GB (2.5 GB with `GGUF_CONTEXT_WINDOW=4096`) | English only, the template does the rest; twice as fast |

The second one is the model we fine-tuned ourselves. Its file is not in this repository:
[backend/training/local_model](backend/training/local_model/README.md) says how to make it and how the two compare.

### First admin

Register in the app, then give that account the admin role in the database (pgAdmin's Query Tool or `psql`):

```sql
UPDATE users SET role = 'admin' WHERE username = 'your_username';
```

After that, an admin can make others admin in the app. Admin → AI settings chooses who writes and has a Test button for
every engine.

## Settings

Settings come from real environment variables first, then from `.env` in the project folder. `.env.example` has the
common ones, `backend/app/core/config.py` has all of them with their defaults.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | signs the logins; at least 32 characters unless `DEBUG=true` |
| `DEBUG` | `true` only on your own computer |
| `POSTGRES_*` | database host, port, name, user and password; `POSTGRES_SSLMODE=require` for AWS RDS |
| `REDIS_*` | host, port, password, `REDIS_ENABLED`, `REDIS_SSL`, `REDIS_REQUIRED` |
| `ALLOWED_ORIGINS`, `ALLOWED_HOSTS` | addresses that may use the API |
| `MODEL_PROVIDER` | who writes: `auto` (the whole chain), `groq`, `hf`, `openai`, `local` or `template` |
| `GROQ_API_KEY`, `GROQ_MODEL` | Groq |
| `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` | any OpenAI-compatible API |
| `ENABLE_LOCAL_LLM`, `GGUF_MODEL_PATH`, `GGUF_GPU_LAYERS` | the local model |
| `RATE_LIMIT_DRAFTS`, `RATE_LIMIT_QA` | drafts (25 in 15 minutes) and questions (30 a minute) allowed per user |
| `ENABLE_RAG` | search the law notes by meaning; needs `requirements-ml.txt` |

## Tests

```powershell
cd backend
pip install -r requirements-dev.txt
pytest -q
ruff check .
mypy --ignore-missing-imports .
```

The tests need no database server, Redis or internet. `python ../scripts/run_eval.py` drafts the 56 example cases in
`backend/tests/eval/cases.yaml` and checks every draft.

## Folders

```
backend/
  app/api/routes/        health, auth, cases, advice, ai, rag, admin
  app/services/          what the routes do: cases, advice, login, usage
  app/nlp/               reading the facts, writing the draft, checking the text
  app/workers/           the worker that writes drafts from the Redis queue
  app/assets/fonts/      Hindi font for the PDFs
  alembic/               database migrations
  tests/                 tests and the 56 example cases
  training/local_model/  fine-tuning of the offline model
frontend/src/            pages, components, hooks, styles, API client
docs/                    proof, local database, AWS
scripts/                 demo data, model download, evaluation
```

## More documentation

- [Proof that it works](docs/PROOF.md)
- [How the project is built](PROJECT-STACK.md)
- [Local PostgreSQL and pgAdmin](docs/LOCAL-POSTGRES-PGADMIN.md)
- [Deploying to AWS](docs/AWS-DEPLOY.md)
- [Training the offline model](backend/training/local_model/README.md)

## License

[MIT](LICENSE.md). The fonts, AI models and libraries have their own licenses, listed in
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
