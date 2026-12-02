@echo off
title BuildWise AI Launcher
echo Starting BuildWise AI Backend on http://127.0.0.1:8000 ...
start "BuildWise Backend" cmd /k "cd /d %~dp0backend && .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

echo Starting BuildWise AI Frontend on http://127.0.0.1:3000 ...
start "BuildWise Frontend" cmd /k "cd /d %~dp0frontend && "C:\Program Files\nodejs\npm.cmd" run dev"

timeout /t 4 >nul
start http://localhost:3000
