@echo off
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
uvicorn backend.app.main:app --port 8000
