# novelist-app

로컬 단일 사용자용 소설 작성 GUI. Novelist 엔진(`engine/`)과 Python ADK 에이전트를 CopilotKit(AG-UI + A2UI)로 연결합니다.

## Quick start

```bash
cp .env.example .env
# OPENAI_APIKEY / OPENAI_BASE_URL / OPENAI_MODEL 또는 Gemini 키 설정

# backend (requires uv: https://docs.astral.sh/uv/)
cd backend
uv sync
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# frontend (다른 터미널)
cd frontend
npm install
npm run dev
```

또는 루트에서 `./scripts/dev.sh` 로 백엔드+프론트를 함께 띄울 수 있습니다.

브라우저: http://127.0.0.1:5173

## Environment

| Variable | Meaning |
| --- | --- |
| `APP_LOCALE` | UI/에이전트 언어 (`ko` 기본) |
| `WS_ROOT` | 소설 워크스페이스 루트 (`./ws`) |
| `LLM_PROVIDER` | `openai` \| `gemini` |
| `OPENAI_APIKEY` / `OPENAI_BASE_URL` / `OPENAI_MODEL` | OpenAI 호환 |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | Gemini |

## Layout

- `engine/` — Novelist scaffold + 9 skills (런타임 소스)
- `ws/<slug>/` — 소설 프로젝트 (gitignore)
- `backend/` — FastAPI + ADK + AG-UI (`/api/agui`)
- `frontend/` — React + Vite + CopilotKit

## Smoke

```bash
./scripts/smoke_create_project.sh
cd backend && uv run pytest -q
```

## Notes

- 표지/일러스트 스튜디오 UI는 후속 작업입니다 (`create-visual-asset` 도구는 이식됨).
- A2UI는 CopilotKit `basicCatalog` + ADK `generate_a2ui` 주입 경로를 사용합니다 (프로토콜 v0.9.1 계열 렌더러).
