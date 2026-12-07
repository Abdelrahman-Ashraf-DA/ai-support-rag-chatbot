@echo off
cd /d "%~dp0.."
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m uvicorn backend.app.main:app --port 8000 --reload
) else (
    python -m uvicorn backend.app.main:app --port 8000 --reload
)
pause
