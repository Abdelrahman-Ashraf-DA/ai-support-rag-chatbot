# ACME Support Chatbot — RAG + n8n + FastAPI

DEPI capstone project (AI Automation / n8n track): a customer-support chatbot that answers from an approved knowledge base using Retrieval-Augmented Generation (RAG), and escalates to human support when the answer is not grounded.

## What works in this repo

- **Knowledge base**: `knowledge_base/acme_faq.pdf` (+ source markdown and demo questions).
- **RAG package** (`rag/`): `ingest_pdf()` chunks + embeds a PDF into PostgreSQL/pgvector; `search()` returns top chunks.
- **FastAPI backend** (`backend/`): `/health`, `/api/chat`, `/api/rag/search`, `/api/documents/*`, `/api/admin/*`.
- **Frontend** (`frontend/`): chat UI + admin page (sources, loading/error, handoff banner).
- **n8n workflow** (`n8n/workflow.json`): Webhook → RAG search → IF handoff → OpenAI → Respond.
- **Cloud-friendly n8n workflows** (`n8n/workflow-cloud-*.json`): direct Qdrant + OpenAI option for n8n Cloud.
- **DB schema**: PostgreSQL + pgvector (`db/init.sql`, `docker-compose.yml`).
- **Tests/docs**: smoke test, test plan, integration log, presentation outline.

## Architecture (task contract)

```text
Customer -> Frontend (HTML/JS :5500) -> FastAPI (:8000) POST /api/chat
         -> n8n Webhook (:5678 /webhook/chatbot)
         -> n8n HTTP Request -> FastAPI POST /api/rag/search -> rag.retrieve.search()
         -> PostgreSQL + pgvector (:5432)
         -> OpenAI Chat Model (gpt-4o-mini) -> Respond to Webhook
         -> FastAPI logs to PostgreSQL -> Frontend -> Customer
```

## Quick start (local demo)

### 1) Prerequisites
- Python 3.11+ (3.13 OK)
- Docker Desktop (for PostgreSQL/pgvector and local n8n)
- Node.js (only if you want `npx n8n`)
- OpenAI API key

### 2) Configure env
```bat
copy .env.example .env
```
Fill `OPENAI_API_KEY` and DB values in `.env`. Keep `.env` private.

### 3) Start PostgreSQL + pgvector
```bat
docker compose up -d
```

### 4) Install backend/RAG deps
```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r backend\requirements.txt
```

### 5) Ingest the demo PDF
```bat
python -m rag.ingest knowledge_base\acme_faq.pdf
```

### 6) Start backend
```bat
uvicorn backend.app.main:app --port 8000 --reload
```
Check: http://localhost:8000/health

### 7) Start n8n and import workflow
```bat
scripts\start_n8n.bat
```
Open http://localhost:5678, import `n8n/workflow.json`, set OpenAI credential, activate workflow.
For local Docker n8n, the workflow uses `http://host.docker.internal:8000/api/rag/search`.

### 8) Start frontend
```bat
cd frontend
python -m http.server 5500
```
Open http://localhost:5500

## Mock mode (no DB / no n8n / no key)

In `.env`:
```env
USE_MOCK_RAG=true
USE_MOCK_N8N=true
```
Then run only the backend + frontend. The backend serves fallback chunks from `knowledge_base/fallback_chunks.json`.

## n8n Cloud option

n8n Cloud cannot call your `localhost` backend directly. Use one of these:

1. **Cloud + local backend via tunnel**: expose `http://localhost:8000` with a tunnel (ngrok/cloudflared) and replace the RAG Search URL in `n8n/workflow.json`.
2. **Cloud-native, OpenAI-only (recommended for the cloud demo)**: import `n8n/workflow-cloud-chat-openai.json`, attach an OpenAI credential, and activate. It retrieves the top FAQ chunks with a Code node, answers only from that context, and escalates when unsure. No Qdrant or localhost needed.
3. **Cloud-native with Qdrant (full vector RAG)**: import `n8n/workflow-cloud-01-ingest-qdrant.json` and `n8n/workflow-cloud-02-chat-qdrant.json`, create Qdrant + OpenAI credentials in n8n Cloud, ingest `knowledge_base/acme_faq.md` (or the PDF text), then chat. This keeps the same grounding/handoff rules.

### n8n Cloud quick check

- Webhook URL after activation: `POST https://<your-instance>.app.n8n.cloud/webhook/chatbot`
- Body: `{"session_id": "demo-1", "message": "What is your return policy?"}`
- Expected shape: `{"answer": "...", "sources": [...], "handoff": false}`

## API contract

- `GET /health` → `{"status":"ok"}`
- `POST /api/chat` body `{"session_id","message"}` → `{"session_id","answer","sources","handoff"}`
- `POST /api/rag/search` body `{"query","top_k"}` → `{"query","chunks":[{"document","chunk_index","content","score"}]}`
- `POST /api/documents/upload` multipart `file`
- `GET /api/documents`
- `GET /api/admin/messages?limit=50`
- `GET /api/admin/handoffs`

## Tests

```bat
python tests\smoke_test.py
```
Manual scenarios: `docs/test_plan.md`.

## Repo layout

```text
backend/        FastAPI app
rag/            ingest + retrieve (pgvector)
frontend/       chat UI + admin
n8n/            workflow exports
db/init.sql     PostgreSQL schema
knowledge_base/ ACME FAQ PDF + demo questions + fallback chunks
docs/           test plan/results/integration log/presentation
scripts/        start scripts
tests/          smoke test
```

## Safety notes

- Never commit `.env` or API keys.
- The bot must answer only from retrieved knowledge; no invented policies/refunds/order actions.
- Handoff is required for refund/cancel/order-specific/payment-dispute/human requests.
- Demo data only (ACME Inc. is fictional).
