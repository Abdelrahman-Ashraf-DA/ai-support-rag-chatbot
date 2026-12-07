@echo off
cd /d "%~dp0.."
set N8N_WEBHOOK_URL=https://depii2026.app.n8n.cloud/webhook/chatbot-demo
set USE_MOCK_N8N=false
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m uvicorn backend.app.main:app --port 8000 --reload
) else (
    python -m uvicorn backend.app.main:app --port 8000 --reload
)
pause
