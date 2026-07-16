#!/usr/bin/env bash
# Arranque local (Linux/Mac/Git-Bash) — backend FastAPI + frontend Vite.
# Uso:  bash run.sh
set -e
RAIZ="$(cd "$(dirname "$0")" && pwd)"

PY="$RAIZ/.venv/Scripts/python.exe"
[ -x "$PY" ] || PY="$RAIZ/.venv/bin/python"
[ -x "$PY" ] || PY="python"

echo "→ Backend en http://localhost:8000/docs"
( cd "$RAIZ" && "$PY" -m uvicorn backend.main:app --reload --port 8000 ) &
BACK=$!

echo "→ Frontend en http://localhost:5173"
( cd "$RAIZ/frontend" && npm run dev )

kill $BACK 2>/dev/null || true
