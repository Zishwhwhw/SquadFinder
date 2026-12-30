#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .local
if [ ! -x .venv/bin/python ]; then
  python3.12 -m venv .venv
fi
if [ -d .local/ws/websockets ]; then
  export PYTHONPATH="$PWD/.local/ws"
fi
export PATH="$PWD/.venv/bin:$PATH"
if ! python -c "import fastapi, httpx, alembic, jwt, uvicorn, websockets, sqlalchemy" 2>/dev/null; then
  python -m pip install -r backend/requirements.txt
fi
if [ ! -f frontend/out/index.html ] || [ -n "$(find frontend/app -type f -newer frontend/out/index.html -print -quit)" ]; then
  (cd frontend && npm install && npm run build)
fi
export UI_DIR="$PWD/frontend/out"
export DATABASE_URL="sqlite:///$PWD/.local/demo.sqlite3"
export TELEGRAM_BOT="" TELEGRAM_SECRET="" TELEGRAM_TOKEN="" SECURE_COOKIE=0 JWT_SECRET=""
cd backend
python -m alembic upgrade head
python -m app.seed
echo "SquadFinder · demo1@example.org / SquadDemo!"
if [ "${1:-}" = "--check" ]; then
  python ../scripts/smoke.py
  exit
fi
echo "http://127.0.0.1:8000 · Ctrl+C kończy pracę serwera."
exec python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
