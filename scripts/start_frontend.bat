@echo off
cd /d "%~dp0..\frontend"
if exist "..\.venv\Scripts\python.exe" (
    "..\.venv\Scripts\python.exe" -m http.server 5500
) else (
    python -m http.server 5500
)
pause
