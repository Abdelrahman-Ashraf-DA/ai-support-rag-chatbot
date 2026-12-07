# Presentation Outline — Customer Support Chatbot with RAG & Knowledge Base

1. **Problem & Goal (1 min):** Customer support teams answer repetitive policy questions; ungrounded chatbots hallucinate. Our MVP answers strictly from verified company PDFs and escalates to a human agent when unsure.
2. **Architecture (1.5 min):**
   - Frontend (`frontend/`, HTML/CSS/JS) → FastAPI (`backend/`, `:8000`) → n8n Workflow (`n8n/workflow.json`, Webhook `/webhook/chatbot`) → FastAPI `POST /api/rag/search` → Python `rag/` + PostgreSQL/pgvector → OpenAI `gpt-4o-mini` → Logged to PostgreSQL (`messages`, `handoffs`).
3. **RAG Pipeline (1.5 min):** PDF text extraction (`pypdf`), chunking (1000 chars, 200 overlap), `text-embedding-3-small` (1536 dims), cosine similarity search in `pgvector`.
4. **n8n Automation & Human Handoff (1.5 min):** Similarity threshold (`RAG_MIN_SCORE = 0.30`), keyword trigger (`human` / `agent`), and `ESCALATE` guard from the LLM prompt.
5. **Live Demo (2 min):**
   - Ask an in-scope FAQ question → grounded answer + cited source chunk.
   - Ask an out-of-scope question → `handoff: true` + human transfer notice.
   - Open `admin.html` → show logged messages, open handoffs, and PDF upload.
