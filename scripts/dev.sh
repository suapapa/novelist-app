#!/usr/bin/env bash
# Run backend + frontend for local development.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [[ ! -f "$ROOT/.env" && -f "$ROOT/.env.example" ]]; then
  echo "Tip: copy .env.example to .env before chatting with the agent."
fi

(
  cd "$ROOT/backend"
  exec uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
) &
BACK_PID=$!

cleanup() {
  kill "$BACK_PID" 2>/dev/null || true
}
trap cleanup EXIT

cd "$ROOT/frontend"
npm run dev
