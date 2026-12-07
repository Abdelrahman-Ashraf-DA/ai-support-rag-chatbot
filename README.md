# Customer Support Chatbot with RAG & Knowledge Base

DEPI Capstone Project — Track: AI Automation Workflow with n8n Professional.

## Architecture

```
Customer -> Frontend (HTML/JS :5500) -> FastAPI (:8000) POST /api/chat
         -> n8n Webhook (/webhook/chatbot)
         -> n8n HTTP Request -> FastAPI POST /api/rag/search -> rag.retrieve.search()
         -> PostgreSQL + pgvector (:5432)
         -> n8n OpenAI Chat Model (gpt-4o-mini) -> Respond to Webhook
         -> FastAPI (logs to PostgreSQL) -> Frontend -> Customer
```

## Project Structure

- `rag/` — PDF extraction, chunking, OpenAI embeddings (`text-embedding-3-small`), and pgvector search (`ingest_pdf`, `search`).
- `knowledge_base/` — `acme_faq.pdf`, `demo_questions.md`, `fallback_chunks.json`, `rag_test_results.md`.
- `n8n/workflow.json` — Importable n8n workflow (`Webhook` → `RAG Search` → `Needs handoff?` → `Answer` / `OpenAI Chat Model` → `Respond to Webhook`).
- `backend/` — FastAPI server (`app/main.py`, `app/db.py`, `requirements.txt`).
- `frontend/` — Customer chat (`index.html`) and Admin dashboard (`admin.html`).
- `db/init.sql` & `docker-compose.yml` — PostgreSQL + `pgvector` schema (`documents`, `document_chunks`, `messages`, `handoffs`).
- `tests/smoke_test.py` — API contract verification script.
- `scripts/` — Windows startup scripts (`start_n8n.bat`, `start_backend.bat`, `start_frontend.bat`).
- `docs/` — Test plan, integration log, test results, and presentation outline.

## Quick Start

### 1. Environment & Python Dependencies

```bat
copy .env.example .env
python -m pip install -r backend\requirements.txt
```

Fill in `OPENAI_API_KEY` and `DATABASE_URL` in `.env` (never commit `.env` to GitHub).

### 2. Database (PostgreSQL + pgvector)

- **With Docker:** `docker compose up -d` (runs `db/init.sql` automatically).
- **Without Docker (Cloud Postgres e.g. Supabase / Neon):** run `db/init.sql` on your database and set `DATABASE_URL` in `.env`.
- Ingest the FAQ PDF:
  ```bat
  python -m rag.ingest knowledge_base\acme_faq.pdf
  ```

### 3. n8n Workflow (n8n Cloud or Local)

1. Open n8n → **Workflows → Import from File** → select `n8n/workflow.json`.
2. Attach your **OpenAI API** credential to **OpenAI Chat Model** (`gpt-4o-mini`).
3. If using **n8n Cloud** (`*.app.n8n.cloud`):
   - Expose FastAPI port `8000` (e.g. via `cloudflared` or `ngrok`, or deploy `backend/`) and update the **RAG Search** HTTP Request node URL to `https://<your-public-url>/api/rag/search`.
   - Set `N8N_WEBHOOK_URL=https://<your-workspace>.app.n8n.cloud/webhook/chatbot` and `USE_MOCK_N8N=false` in `.env`.
4. Toggle the workflow **Active**.

### 4. Run Backend, Frontend & Smoke Test

```bat
scripts\start_backend.bat
scripts\start_frontend.bat
python tests\smoke_test.py
```

- Chat UI: `http://localhost:5500`
- Admin Dashboard: `http://localhost:5500/admin.html`
- FastAPI Swagger Docs: `http://localhost:8000/docs`
