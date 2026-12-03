@echo off
cd /d "%~dp0.."
call .venv\Scripts\activate
python -m uvicorn app:app --app-dir backend --host 127.0.0.1 --port 8000
