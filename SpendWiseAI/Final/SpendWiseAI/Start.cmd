@echo off
cd /d "%~dp0"
if exist "%USERPROFILE%\.cache\huggingface\hub\models--sentence-transformers--all-MiniLM-L6-v2\snapshots" set HF_HUB_OFFLINE=1
echo Open http://127.0.0.1:8187 once Uvicorn starts.
python app.py
pause


