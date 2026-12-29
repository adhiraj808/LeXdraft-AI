# How LeXdraft-AI is built

## 1. Overview

```text
React app (Vite, served by nginx)
        |  REST + JSON, login token (JWT)
        v
FastAPI backend ------------ PostgreSQL   users, cases, drafts, advice, AI usage
        |        \
        |         +--------- Redis        cache, progress messages, queue of drafts (optional)
        |                      |
        |                      v
        |                    arq worker   writes the drafts from the queue
        v
Drafting: spaCy -> case type -> law notes (optional) -> writing engine -> PDF
                                                        cloud AI -> local model -> template
```

Docker Compose starts five services: `postgres`, `redis`, `backend`, `worker` and `frontend`. Without Redis there is no
queue: the backend writes the drafts itself and keeps a small cache in memory.

## 2. Frontend (`frontend/`)

React 18, Vite 8, JavaScript, React Router, Axios, React Hot Toast, Lucide icons. The styles are plain CSS in
`src/index.css` and `src/styles/`; the fonts are part of the build, so they work without internet.

| Page | File in `src/pages/` | Address |
|---|---|---|
| Sign in, register | `LoginPage`, `RegisterPage` | `/login`, `/register` |
| Dashboard | `DashboardPage` | `/dashboard` |
| Draft from a chat message | `NewChatPage` | `/cases/aichat` |
| Draft from a form | `NewCasePage` | `/cases/new` |
| My cases, one case | `CaseListPage`, `CaseDetailPage` | `/cases`, `/cases/:id` |
| Legal advice | `AdvicePage` | `/advice` |
| Admin panel | `AdminPage` with `components/admin/` | `/admin` |

`src/services/api.js` holds the API client: `authAPI`, `casesAPI`, `adviceAPI`, `aiAPI`, `adminAPI` and `healthAPI`. It
adds the login token from `localStorage` to every request and sends the user to `/login` when the token is no longer
valid. `VITE_API_URL` stays empty when the app and the API have the same address.

## 3. Backend (`backend/`)

FastAPI with Uvicorn; the Docker image runs it under Gunicorn with one worker process. The entry point is `main.py`.

```text
app/api/routes/   addresses of the API
app/services/     what they do
app/models/       database tables (SQLAlchemy)
app/schemas/      checks on requests and responses (Pydantic)
app/core/         settings, login, rate limits, middleware, logging
app/db/           PostgreSQL and Redis
app/nlp/          reading, writing and checking text
app/workers/      the arq worker
app/utils/        PDF
```

| Group under `/api/v1` | What it does |
|---|---|
| `/health` | state of database, Redis and spaCy; `/health/live` only says that the server runs |
| `/auth` | register, login, refresh, logout, Google login |
| `/cases` | new case from a form or a prompt, list, details, write again, live progress, PDF, delete |
| `/advice` | ask a legal question, earlier questions, delete them |
| `/ai` | which engines are ready, how many drafts and questions the user has left |
| `/admin` | overview, users, cases, AI settings, test of each engine |
| `/rag` | add law documents, state of the search |

The generated documentation is at `/docs` and `/redoc`.

## 4. Data

**PostgreSQL 15** through SQLAlchemy 2 and asyncpg. Alembic migrations (`alembic/versions/`) run at every start. Tables:
`users`, `cases`, `drafts`, `chat_history`, `ai_usage`, `app_settings`, `token_blacklist`.

**Redis 7** is optional. It keeps finished drafts for 24 hours, carries the live progress of a draft and holds the queue
for the worker. PostgreSQL always has the real data.

## 5. Login and security

- Passwords are stored as bcrypt hashes. Login gives a signed token (JWT, HS256); logout puts it on `token_blacklist`.
- Google login checks the ID token with `google-auth`.
- Two roles: `advocate` and `admin`.
- Limits per user for drafts and questions (slowapi), a list of allowed host names, and security headers.
- The backend does not start without a real `SECRET_KEY` unless `DEBUG=true`. The one in `.env.example` is refused too.

## 6. From facts to draft

`app/nlp/pipeline.py` runs these steps:

1. **Clean the text and read it.** spaCy (`en_core_web_sm`) and our own rules find people, places, dates, amounts, courts
   and sections. `language.py` reads Hindi and Hinglish: number words, dates, names. `parties.py` tells from the events
   who complains about whom ("X lent money to Y": X complains) and leaves the side open when they do not say it. When
   nobody is named, it tells the sides apart by their role ("Landlord wants to evict tenant").
2. **Case type** by keywords (`classifier.py`). A trained classifier in `.cache/models/classifier_model` is used instead
   when there is one; none is included.
3. **Law notes**, only with ChromaDB installed (`requirements-ml.txt`): the search finds up to three matching notes from
   `advice_knowledge.py`.
4. **Writing** (next section).
5. **PDF** when the user asks for it: ReportLab, A4, with HarfBuzz for correct Hindi letters.

### Who writes

Every draft and every legal answer goes through one class, `WritingEngine` in `app/nlp/generator/engine.py`:

```text
1. Cloud AI       Groq, Hugging Face or any OpenAI-compatible API
        ↓ no internet, no key, limit reached or a wrong text
2. Local model    Gemma 4 E2B, no internet needed
        ↓ model file missing, too slow or a wrong text
3. Template       fixed wording for drafts, checked law notes for advice
```

The AI words only two parts of a draft: the facts and the reliefs. The rest always comes from the template.

`grounding.py` compares every AI text with what the user wrote. A name, date, amount, bank, section or document that the
user never mentioned makes the text fail. The model gets one more try with the list of mistakes, then the next engine
takes over. Facts that are missing appear as `[TO BE CONFIRMED: ...]`.

Facts can be in English, Hindi or Hinglish. A draft is in English or Hindi, a legal answer is in the language of the
question.

### Local model

The default is Gemma 4 E2B (Apache-2.0, 3.1 GB, about 3.3 GB of memory). The project's own fine-tuned Qwen3-1.7B
(1.3 GB) can be chosen with `GGUF_MODEL_PATH`; it is only asked for English, because its Hindi is not reliable. Both run
through `llama-cpp-python`. [backend/training/local_model](backend/training/local_model/README.md) has the training
steps and the comparison.

### Settings and usage

`MODEL_PROVIDER` in `.env` decides who writes: `auto` (all three), `groq`, `hf`, `openai`, `local` or `template`. An admin
can change it under Admin → AI settings; that choice is stored in `app_settings` and wins.

Every AI call is stored in `ai_usage` with engine, result and time. The admin panel shows these numbers next to the
current rate limits.

## 7. Packages

| File in `backend/` | For |
|---|---|
| `requirements.txt` | running the app: about 300 to 400 MB of memory |
| `requirements-local-llm.txt` | the local model |
| `requirements-ml.txt` | search in the law notes with ChromaDB |
| `requirements-training.txt` | training models (PyTorch, Transformers) |
| `requirements-dev.txt` | tests, ruff, mypy |

The normal Docker image (`Dockerfile`, Python 3.11) has the first two, `Dockerfile.ml` has ChromaDB.

## 8. Tests and CI

`backend/tests/` uses pytest with an in-memory SQLite database. No test can reach the internet or load a real model.

| File | Tests |
|---|---|
| `test_api.py`, `test_services.py` | routes, login, cases |
| `test_advice_and_admin.py` | legal advice, admin panel, usage |
| `test_nlp.py`, `test_parties.py`, `test_drafting.py`, `test_languages.py` | reading facts, who is on which side, drafts, Hindi and Hinglish |
| `test_engine.py` | cloud → local model → template, and the check of AI texts |
| `test_redis_client.py`, `test_fuzz.py` | work without Redis, odd input |

`scripts/run_eval.py` drafts the 56 cases in `tests/eval/cases.yaml` with a real engine and writes a report to
`docs/proof/`. The results are in [docs/PROOF.md](docs/PROOF.md).

GitHub Actions: `ci.yml` (tests, ruff, mypy, frontend and Docker builds), `cd.yml` (publishes images from `main`),
`security.yml` (looks for secrets in the code).
