# n8n Cloud Setup (DEPI Support Chatbot)

This guide covers the two cloud options. Use **Option A** for the fastest working demo.

## Option A — OpenAI-only (recommended for n8n Cloud)

**File:** `n8n/workflow-cloud-chat-openai.json`

1. In n8n Cloud, open **Workflows → Create workflow → ⋯ → Import JSON**.
2. Import `n8n/workflow-cloud-chat-openai.json`.
3. Open **OpenAI Chat Model** and create/attach an **OpenAI** credential with your API key.
4. Click **Publish** (or toggle **Active**).
5. Call the webhook:

```bash
curl -X POST "https://<your-instance>.app.n8n.cloud/webhook/chatbot" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"demo-1","message":"What is your return policy?"}'
```

Expected response shape:

```json
{
  "answer": "...",
  "sources": [{"document": "acme_faq.md", "chunk_index": 1, "score": 0.85}],
  "handoff": false
}
```

**What it does:** a Code node scores the ACME FAQ chunks lexically, keeps the top 4, and sends only those to `gpt-4o-mini`. The IF node and the `ESCALATE` check handle human handoff. No Qdrant or localhost required.

## Option B — Qdrant vector RAG (full RAG on Cloud)

**Files:** `n8n/workflow-cloud-01-ingest-qdrant.json`, `n8n/workflow-cloud-02-chat-qdrant.json`

1. Create a Qdrant Cloud cluster and a collection named `support_kb` with **1536 dimensions** and **Cosine** distance.
2. In n8n Cloud, create **OpenAI** and **Qdrant** credentials.
3. Import both workflows and attach the credentials.
4. Run **01 — Ingest** and upload `knowledge_base/acme_faq.md` through its Form Trigger.
5. Publish **02 — Chat** and use its chat URL.

## Option C — Local FastAPI + pgvector (task architecture)

Use `n8n/workflow.json` with a public tunnel to the local backend:

```bash
ngrok http 8000
```

Then replace `http://host.docker.internal:8000/api/rag/search` in the **RAG Search** node with `https://<tunnel>/api/rag/search`.

## Security

- Never commit `.env` or API keys.
- Store keys in n8n **Credentials** only.
- The ACME data is fictional demo data.
