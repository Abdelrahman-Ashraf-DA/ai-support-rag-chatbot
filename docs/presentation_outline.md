# Presentation Outline (5-7 min)

1. Problem: repetitive support questions, need fast grounded answers.
2. Solution: RAG chatbot (FAQ/PDF -> chunks/embeddings -> retrieve -> answer).
3. Architecture: Frontend -> FastAPI -> n8n webhook -> RAG search -> OpenAI -> response.
4. Live demo:
   - Ask an in-scope FAQ question (show answer + sources).
   - Ask an out-of-scope/refund question (show handoff).
   - Show n8n execution / admin page / DB rows.
5. Safety & limits: no invented policy, no real actions, secrets in env/credentials.
6. What we learned / next steps: better Arabic retrieval, real helpdesk integration, analytics.
