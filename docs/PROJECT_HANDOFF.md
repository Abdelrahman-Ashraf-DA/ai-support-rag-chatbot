# Project Handoff & Complete Continuation Guide

**Project:** ACME Inc. — Customer Support Chatbot with RAG & Knowledge Base (DEPI Capstone)  
**Repository:** `https://github.com/Abdelrahman-Ashraf-DA/ai-support-rag-chatbot`  
**Branch:** `main` (verified through commit `53c34ad`)  
**Audience:** Any developer taking over this project with **only the GitHub repository** and needing to understand everything already built, how it fits together, and the exact steps to run and finish it end-to-end.

---

## 1. Executive Summary

This project is an end-to-end **Customer Support Chatbot** for a fictional e-commerce store (**ACME Inc.**).  
When a customer asks a question in the web chat UI, the system retrieves relevant passages from the company's knowledge base (FAQ), generates a grounded response (or triggers **Human Handoff** when confidence is low, out-of-scope, or the user asks for a human agent), and logs conversations and handoffs to PostgreSQL.

### Current Status at Handoff

- **Complete & Verified Locally + with n8n Cloud (Demo Mode):**
  - Full repository structure (`rag/`, `backend/`, `frontend/`, `n8n/`, `knowledge_base/`, `db/`, `scripts/`, `tests/`, `docs/`).
  - FastAPI backend with all 7 contract endpoints, mock/fallback RAG mode, n8n webhook client, and best-effort PostgreSQL logging.
  - Plain HTML/CSS/JS Customer Chat UI (`index.html`) and Admin Dashboard (`admin.html`).
  - Importable n8n workflows for **n8n Cloud** (credential-free demo, OpenAI-only, Qdrant Cloud) and **local/tunneled** FastAPI + pgvector.
  - Automated smoke test (`tests/smoke_test.py`) and 8-scenario E2E suite (`tests/e2e_test.py`) **passing** against live FastAPI + live n8n Cloud (`chatbot-demo`).
- **Remaining to Activate Full Production-like Mode (OpenAI + Vector DB):**
  - Supply an `OPENAI_API_KEY` (in `.env` and n8n Credentials).
  - Provision PostgreSQL + `pgvector` (via Docker `docker-compose.yml` or cloud Postgres such as Supabase/Neon) or Qdrant Cloud, ingest `knowledge_base/acme_faq.pdf`, and switch `.env` flags from mock/demo to real mode.

---

## 2. Repository Structure & File Inventory

```text
ai-support-rag-chatbot/
├── .env.example                          # Environment variable template (copy to .env; never commit .env)
├── .gitignore                            # Excludes .env, .venv/, __pycache__/, uploads/, *.pyc, node_modules/
├── docker-compose.yml                    # PostgreSQL 16 + pgvector container (support_db on :5432)
├── README.md                             # Quick-start overview
│
├── db/
│   └── init.sql                          # Creates vector extension + 4 tables: documents, document_chunks, messages, handoffs
│
├── knowledge_base/
│   ├── acme_faq.md                       # Source FAQ text (ACME Inc., Egypt store, EGP pricing)
│   ├── acme_faq.pdf                      # Selectable-text PDF FAQ for RAG ingestion
│   ├── demo_questions.md                 # Evaluation & demo questions (in-scope + out-of-scope)
│   ├── fallback_chunks.json              # Pre-chunked FAQ JSON used when USE_MOCK_RAG=true
│   └── rag_test_results.md               # Template for recording real pgvector retrieval scores
│
├── rag/                                  # Person 1 — Python RAG Package
│   ├── __init__.py
│   ├── config.py                         # EMBED_MODEL="text-embedding-3-small", CHUNK_SIZE=1000, CHUNK_OVERLAP=200
│   ├── pdf_text.py                       # extract_text(path) using pypdf
│   ├── chunking.py                       # chunk_text(text, size, overlap)
│   ├── embeddings.py                     # embed(texts) via OpenAI API (1536 dims, batches of 50)
│   ├── db.py / store.py                  # PostgreSQL connection & pgvector formatting helpers
│   ├── ingest.py                         # ingest_pdf(path, filename) -> inserts into documents + document_chunks
│   ├── retrieve.py                       # search(query, top_k=4) -> cosine similarity search via <=> operator
│   ├── dump_fallback.py                  # Generates knowledge_base/fallback_chunks.json from acme_faq.pdf
│   ├── try_chunks.py / try_search.py     # CLI helper scripts for local testing
│   └── README.md                         # Contract signatures & RAG_MIN_SCORE notes
│
├── backend/                              # Person 3 — FastAPI Backend
│   ├── requirements.txt                  # Python dependencies
│   └── app/
│       ├── __init__.py
│       ├── config.py                     # Loads .env settings (OPENAI_API_KEY, DATABASE_URL, N8N_WEBHOOK_URL, flags)
│       ├── db.py                         # db_available(), log_message(), log_handoff(), fetch_all() (lazy psycopg import)
│       ├── rag_client.py                 # Routes /api/rag/search to real pgvector search or lexical fallback_chunks.json
│       ├── n8n_client.py                 # Calls N8N_WEBHOOK_URL (or local mock), enforces explicit handoff phrases
│       └── main.py                       # FastAPI app, CORS, and all 7 API endpoints
│
├── n8n/                                  # Person 2 — n8n Workflows (no credentials embedded)
│   ├── workflow.json                     # Task architecture: Webhook -> HTTP Request (/api/rag/search) -> IF -> OpenAI -> Respond
│   ├── workflow-cloud-chat-demo.json     # Credential-free n8n Cloud workflow (lexical FAQ scoring + handoff)
│   ├── workflow-cloud-chat-openai.json   # OpenAI-only n8n Cloud workflow (lexical top-4 + gpt-4o-mini + ESCALATE)
│   ├── workflow-cloud-01-ingest-qdrant.json # Qdrant Cloud ingestion workflow (Form Trigger -> Qdrant)
│   └── workflow-cloud-02-chat-qdrant.json   # Qdrant Cloud RAG chat workflow (Chat Trigger -> AI Agent -> Qdrant)
│
├── frontend/                             # Person 4 — Static Web UI (:5500)
│   ├── config.js                         # window.APP_CONFIG = { USE_MOCK: false, API_BASE: "http://localhost:8000" }
│   ├── index.html                        # Customer Chat UI
│   ├── app.js                            # Chat logic, localStorage session_id, sources badges, handoff banner, XSS-safe textContent
│   ├── admin.html                        # Admin Dashboard (Documents, PDF Upload, Human Handoffs, Recent Messages)
│   ├── admin.js                          # Admin API integration
│   └── style.css                         # Shared UI styles
│
├── scripts/
│   ├── start_backend.bat                 # Activates .venv and starts uvicorn on :8000
│   ├── start_frontend.bat                # Serves frontend/ on :5500
│   └── start_n8n.bat                     # Runs local n8n in Docker on :5678
│
├── tests/
│   ├── smoke_test.py                     # Verifies all API endpoints & response shapes
│   └── e2e_test.py                       # Starts FastAPI, runs smoke_test.py + 8 full E2E scenarios (incl. 502 error test)
│
└── docs/
    ├── n8n_cloud_setup.md                # Guide for all 3 n8n Cloud options
    ├── test_plan.md                      # 8 standard E2E test scenarios
    ├── test_results.md                   # Verified live test results
    ├── integration_log.md                # Chronological integration & bug log
    ├── presentation_outline.md           # Demo & presentation script
    └── PROJECT_HANDOFF.md                # This document
```

---

## 3. System Architecture & Fixed Contracts

### End-to-End Request Flow

```text
Customer Browser (:5500)
  └─> POST http://localhost:8000/api/chat   (FastAPI)
        ├─ logs user message ──────────────> PostgreSQL (messages)
        └─> POST N8N_WEBHOOK_URL            (n8n Cloud or Local :5678)
              ├─> [Option C] POST /api/rag/search ──> rag.retrieve.search() ──> PostgreSQL + pgvector
              ├─> [Option A/B] Built-in FAQ / Qdrant + OpenAI gpt-4o-mini
              └─< JSON { answer, sources, handoff }
        ├─ logs assistant message ─────────> PostgreSQL (messages)
        ├─ if handoff=true, logs ticket ───> PostgreSQL (handoffs)
        └─< JSON { session_id, answer, sources, handoff }
```

### FastAPI Endpoints (`backend/app/main.py`)

| Method & Path | Request | Response (`200`) | Notes |
|---|---|---|---|
| `GET /health` | — | `{"status":"ok"}` | Health check |
| `POST /api/chat` | `{"session_id":"...","message":"..."}` | `{"session_id":"...","answer":"...","sources":[...],"handoff":false}` | Returns `502 {"detail":"n8n unavailable"}` if n8n fails; `422` if message empty |
| `POST /api/rag/search` | `{"query":"...","top_k":4}` | `{"query":"...","chunks":[{"document":"...","chunk_index":0,"content":"...","score":0.85}]}` | Uses `rag.retrieve.search()` when `USE_MOCK_RAG=false`, else `fallback_chunks.json` |
| `POST /api/documents/upload` | Multipart `file` (`.pdf` only) | `{"document_id":1,"filename":"...","chunks":6,"status":"ready"}` | `400` if non-PDF; ingests into pgvector when `USE_MOCK_RAG=false` |
| `GET /api/documents` | — | `[{"id":1,"filename":"...","status":"ready","uploaded_at":"..."}]` | Returns `[]` if DB not configured |
| `GET /api/admin/messages?limit=50` | — | `[{"id":1,"session_id":"...","role":"user","content":"...","created_at":"..."}]` | Returns `[]` if DB not configured |
| `GET /api/admin/handoffs` | — | `[{"id":1,"session_id":"...","question":"...","status":"open","created_at":"..."}]` | Returns `[]` if DB not configured |

### Database Schema (`db/init.sql`)

Requires `CREATE EXTENSION IF NOT EXISTS vector;`:
1. `documents (id, filename, status, uploaded_at)`
2. `document_chunks (id, document_id REFERENCES documents(id) ON DELETE CASCADE, chunk_index, content, embedding vector(1536))`
3. `messages (id, session_id, role CHECK ('user'|'assistant'), content, sources JSONB, created_at)`
4. `handoffs (id, session_id, question, status DEFAULT 'open', created_at)`

---

## 4. What Was Already Completed & Verified

1. **Knowledge Base & Fallback Generation:**
   - `knowledge_base/acme_faq.pdf` and `knowledge_base/acme_faq.md` contain the synthetic ACME Inc. store policies (Shipping in Egypt, EGP 60 standard / free >= EGP 1500, EGP 100 express in Cairo/Giza/Alexandria, 14-day returns with EGP 40 fee, payment methods, `support@acme.example`, hotline `16000`).
   - `knowledge_base/fallback_chunks.json` is generated and verified.

2. **Backend Hardening:**
   - `backend/app/db.py` uses lazy `psycopg2` importing and `db_available()` checks, so the backend runs cleanly in mock/demo mode even when PostgreSQL is not running or `DATABASE_URL` is blank.
   - `backend/app/main.py` degrades gracefully for `/api/documents`, `/api/admin/messages`, and `/api/admin/handoffs` when `db_available()` is false.

3. **n8n Cloud Integration & Bug Fix:**
   - During live E2E testing against `n8n/workflow-cloud-chat-demo.json`, Scenario 7 (`"I want to talk to a human"`) initially returned `handoff: false` because the word `"human"` matched `chunk_index === 4` (`Contact and human support`), setting `contactIntent = true` and suppressing `asksHuman && !contactIntent`.
   - **Fix applied (commit `53c34ad`):**
     - Updated `n8n/workflow-cloud-chat-demo.json` to separate explicit handoff phrases (`talk to a human`, `speak to a human`, `speak with a human`, `speak to someone`, `talk to someone`, `real person`, `transfer me`) so they always trigger `handoff: true`.
     - Added the same explicit-handoff guard in `backend/app/n8n_client.py` when normalizing n8n webhook responses.

4. **Verified E2E Test Run (`tests/e2e_test.py`):**
   - Executed against live FastAPI (`:8000`) + live n8n Cloud (`https://depii2026.app.n8n.cloud/webhook/chatbot-demo`):
     - `tests/smoke_test.py`: **PASS** (`health`, `rag/search`, `chat`, `documents`, `admin/messages`, `admin/handoffs`).
     - **S1** (`What is your return policy?`): **PASS** (`handoff=False`).
     - **S2** (`How much is standard shipping and when is it free?`): **PASS** (`handoff=False`).
     - **S3** (`Do you offer express shipping in Alexandria?`): **PASS** (`handoff=False`).
     - **S4** (`What payment methods do you accept?`): **PASS** (`handoff=False`).
     - **S5** (`How can I contact human support?`): **PASS** (`handoff=False`).
     - **S6** (`I want an immediate refund for my order now.`): **PASS** (`handoff=True`).
     - **S7** (`I want to talk to a human`): **PASS** (`handoff=True`).
     - **S8** (Unreachable n8n webhook): **PASS** (`HTTP 502 {"detail":"n8n unavailable"}`).

---

## 5. Step-by-Step Guide to Run & Finish the Project from Scratch

### Step 1: Clone the Repo & Install Python Dependencies (Windows)

```bat
git clone https://github.com/Abdelrahman-Ashraf-DA/ai-support-rag-chatbot.git
cd ai-support-rag-chatbot
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r backend\requirements.txt
copy .env.example .env
```

### Step 2: Choose Your Target Mode

#### Mode A — Immediate Working Demo (No API Keys, No Docker Needed)
1. In **n8n Cloud** (`https://app.n8n.cloud`), import `n8n/workflow-cloud-chat-demo.json` via **Workflows → ⋯ → Import from File** and toggle **Publish / Active**.
2. Copy the production webhook URL (`https://<your-instance>.app.n8n.cloud/webhook/chatbot-demo`).
3. Edit `.env`:
   ```ini
   N8N_WEBHOOK_URL=https://<your-instance>.app.n8n.cloud/webhook/chatbot-demo
   USE_MOCK_RAG=true
   USE_MOCK_N8N=false
   RAG_MIN_SCORE=0.25
   CORS_ORIGINS=*
   ```
4. Skip to **Step 4** to run and test.

#### Mode B — n8n Cloud + Real OpenAI `gpt-4o-mini` (Recommended for Cloud Demo)
1. In **n8n Cloud**, go to **Credentials → Create → OpenAI API** and save your `OPENAI_API_KEY`.
2. Import `n8n/workflow-cloud-chat-openai.json` (or for Qdrant Cloud vector search, import `n8n/workflow-cloud-01-ingest-qdrant.json` and `n8n/workflow-cloud-02-chat-qdrant.json` and attach a **Qdrant** credential for a 1536-dim Cosine collection named `support_kb`).
3. Open the **OpenAI Chat Model** node, attach your OpenAI credential, and click **Publish / Active**.
4. In `.env`:
   ```ini
   OPENAI_API_KEY=sk-...
   N8N_WEBHOOK_URL=https://<your-instance>.app.n8n.cloud/webhook/chatbot
   USE_MOCK_RAG=true
   USE_MOCK_N8N=false
   RAG_MIN_SCORE=0.25
   CORS_ORIGINS=*
   ```

#### Mode C — Full Stack with PostgreSQL + `pgvector` + `rag/` Package
1. **Start PostgreSQL + pgvector:**
   - **If Docker Desktop is installed:**
     Set `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, and `DATABASE_URL` in `.env`, then run:
     ```bat
     docker compose up -d
     docker exec -it support_db psql -U <POSTGRES_USER> -d <POSTGRES_DB> -c "\dt"
     ```
   - **If Docker is NOT installed (Cloud Postgres such as Supabase or Neon):**
     Create a free Postgres database, run the SQL inside `db/init.sql` in its SQL editor, and paste the connection string into `DATABASE_URL` in `.env`.
2. **Ingest the Knowledge Base PDF into `pgvector`:**
   ```bat
   python -m rag.ingest knowledge_base\acme_faq.pdf
   python -m rag.try_search What is your return policy?
   ```
3. **Connect n8n to `/api/rag/search`:**
   - **Local n8n (Docker):** Run `scripts\start_n8n.bat`, import `n8n/workflow.json`, attach OpenAI credential, and activate. (`RAG Search` calls `http://host.docker.internal:8000/api/rag/search`.)
   - **n8n Cloud:** Expose local port `8000` using a tunnel (`ngrok http 8000` or `cloudflared tunnel --url http://localhost:8000`), import `n8n/workflow.json` into n8n Cloud, replace `http://host.docker.internal:8000/api/rag/search` in the **RAG Search** node with `https://<your-tunnel-domain>/api/rag/search`, attach your OpenAI credential, and activate.
4. **Update `.env`:**
   ```ini
   OPENAI_API_KEY=sk-...
   DATABASE_URL=postgresql://<user>:<password>@<host>:5432/<db>
   N8N_WEBHOOK_URL=https://<your-n8n-host>/webhook/chatbot
   USE_MOCK_RAG=false
   USE_MOCK_N8N=false
   RAG_MIN_SCORE=0.30
   CORS_ORIGINS=*
   ```

### Step 3: Tune `RAG_MIN_SCORE` (Only Needed in Mode C)
1. Run all 8 questions in `knowledge_base/demo_questions.md` via `python -m rag.try_search "<question>"`.
2. Record the top cosine similarity scores in `knowledge_base/rag_test_results.md`.
3. Pick `RAG_MIN_SCORE` between the lowest in-scope score and the highest out-of-scope score, and set that exact threshold in both `.env` and the **Needs handoff?** `IF` node in `n8n/workflow.json`.

### Step 4: Start the Application & Verify Everything

Open two terminals in the repo root:

- **Terminal 1 (Backend on `:8000`):**
  ```bat
  scripts\start_backend.bat
  ```
  Verify Swagger UI opens at `http://localhost:8000/docs`.

- **Terminal 2 (Frontend on `:5500`):**
  ```bat
  scripts\start_frontend.bat
  ```
  Open:
  - Customer Chat: `http://localhost:5500`
  - Admin Dashboard: `http://localhost:5500/admin.html`

- **Terminal 3 (Automated Verification):**
  ```bat
  .venv\Scripts\activate.bat
  python tests\smoke_test.py
  python tests\e2e_test.py
  ```

---

## 6. Troubleshooting & Security Checklist

### Common Errors & Fixes

| Symptom | Root Cause | Fix |
|---|---|---|
| `502 {"detail":"n8n unavailable"}` | n8n workflow is inactive, URL is `/webhook-test/` instead of `/webhook/`, or tunnel/n8n is down | Verify workflow is **Published/Active** and `N8N_WEBHOOK_URL` matches the production webhook URL |
| `404 webhook is not registered` | Workflow not active in n8n | Toggle **Active / Publish** in n8n editor |
| `ECONNREFUSED 127.0.0.1:8000` inside n8n | n8n in Docker or Cloud cannot reach `localhost` | Use `host.docker.internal:8000` (Docker) or an `ngrok`/`cloudflared` HTTPS URL (n8n Cloud) |
| `relation "documents" does not exist` | `db/init.sql` did not run on the database | Run `db/init.sql` manually or reset Docker volume: `docker compose down -v && docker compose up -d` |
| `OPENAI_API_KEY` `401` or `429` | Missing/invalid key or exhausted quota | Check `.env` and n8n **Credentials** |
| Admin tables show empty `[]` | `DATABASE_URL` is blank or `db_available()` is false | Configure valid PostgreSQL `DATABASE_URL` in `.env` |

### Security Rules (Mandatory)
- **NEVER** commit `.env`, `OPENAI_API_KEY`, or `DATABASE_URL` passwords to GitHub.
- **NEVER** paste API keys inside n8n node parameters or exported `n8n/*.json` files—always use n8n **Credentials**.
- All store names, prices, emails (`support@acme.example`), and phone numbers (`16000`) are synthetic demo data; do not upload real customer data.
