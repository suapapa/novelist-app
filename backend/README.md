# novelist-app backend

FastAPI service for project/file APIs (agent wiring in later phases).

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Tests: `uv run pytest -q`

From repo root, copy `.env.example` to `.env` as needed.
