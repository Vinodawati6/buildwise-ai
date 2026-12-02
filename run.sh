#!/usr/bin/env bash
set -e

echo "=== [1/3] Installing Python backend packages ==="
python3 -m pip install -r backend/requirements.txt

echo "=== [2/3] Installing Frontend packages ==="
(cd frontend && npm install)

echo "=== [3/3] Starting BuildWise AI Backend (:8000) & Frontend (:3000) ==="
uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000 > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID (logs: /tmp/backend.log)"

cd frontend
npm run dev -- -H 0.0.0.0 -p 3000
