#!/usr/bin/env bash
# One-command local start (macOS / Linux). Backend: http://localhost:5000  Frontend: http://localhost:5173
set -e
cd "$(dirname "$0")/.."
command -v python3 >/dev/null || { echo "Python 3 is required"; exit 1; }
command -v npm >/dev/null || { echo "Node.js (npm) is required"; exit 1; }
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt
[ -f .env ] || cp .env.example .env
(cd frontend && npm install --silent)
python backend/app.py &
API_PID=$!
trap "kill $API_PID 2>/dev/null" EXIT
echo "Open http://localhost:5173  (log in with any username, e.g. demo)"
cd frontend && npm run dev
