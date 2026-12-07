@echo off
call .venv\Scripts\activate.bat
uvicorn backend.app.main:app --port 8000 --reload
