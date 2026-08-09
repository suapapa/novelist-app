# novelist-app backend

FastAPI service for project/file APIs (agent wiring in later phases).

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

From repo root, copy `.env.example` to `.env` as needed.
