# novelist-app — Implementation Plan

> Status: **Implemented through Phase 5** (2026-08-09). Follow-ups: cover studio UI, multi-user.
> Brand: **novelist-app** · Locale default: **ko** (env-selectable)

---

## 1. Product Summary

Local single-user GUI that wraps the Novelist agent workflow (`_ref/novelist`) so authors can create, edit, and manage novel Markdown workspaces in the browser.

| Concern | Decision |
| --- | --- |
| Users | Local single-user now; multi-user later |
| Project storage | `./ws/<novel-title-slug>/` (scaffold-compatible Markdown tree) |
| Agent runtime | **Google ADK (Python)** — not Go |
| Skills | All **9** Novelist skills, invoking existing Python harness scripts |
| Agent ↔ UI transport | **AG-UI** |
| Generative UI | **A2UI v0.9.1** via CopilotKit catalog/renderer |
| Frontend shell | **React + CopilotKit** |
| LLM | **Gemini *or* OpenAI-compatible** (env-selected; OpenAI-compatible is primary for the author) |
| Language | Default `ko`; override via env |
| Workspaces | Concurrent tab sessions (multiple agents/projects at once) |
| Editing | In-browser Markdown editor + agent chat/UI (no external IDE required) |
| Cover / raster visuals | Skill code ported; **cover generation UX deferred** to a follow-up |

---

## 2. Architecture

```text
┌─────────────────────────────────────────────────────────────────┐
│  frontend/  (React + Vite + CopilotKit)                         │
│  Landing → Workspace tabs → Chat (A2UI) + File tree + Editor    │
└──────────────────────────────┬──────────────────────────────────┘
                               │ AG-UI (HTTP/SSE)
┌──────────────────────────────▼──────────────────────────────────┐
│  backend/  (Python ADK + AG-UI / CopilotKit middleware)         │
│  NovelistAgent · skill tools · workspace I/O · LLM router       │
└──────────────────────────────┬──────────────────────────────────┘
                               │ subprocess / in-process
┌──────────────────────────────▼──────────────────────────────────┐
│  engine/  (copied from _ref/novelist)                           │
│  prompts/AGENTS.md · skills/*/SKILL.md · skills/*/scripts/*.py  │
│  assets/scaffold/                                               │
└──────────────────────────────┬──────────────────────────────────┘
                               │ read/write
┌──────────────────────────────▼──────────────────────────────────┐
│  ws/<slug>/   project.md, characters/, chapters/, …             │
└─────────────────────────────────────────────────────────────────┘
```

### Protocol split

- **AG-UI**: bidirectional event stream (messages, tool calls, state, HITL).
- **A2UI v0.9.1**: declarative surfaces (forms, choice lists, progress, confirmations) rendered by CopilotKit instead of plain “다음 제안” text.
- Agent proposes UI via `generate_a2ui` (or catalog-injected tool); user actions return as AG-UI events and continue the propose → input → generate → propose loop.

### LLM routing

Env-driven provider switch (exact names finalized in `.env.example`):

| Variable | Purpose |
| --- | --- |
| `LLM_PROVIDER` | `openai` \| `gemini` |
| `OPENAI_APIKEY` / `OPENAI_BASE_URL` / `OPENAI_MODEL` | OpenAI-compatible path |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | Gemini path |
| `APP_LOCALE` | UI + agent reply language (`ko` default) |
| `WS_ROOT` | Workspace root (default `./ws`) |

---

## 3. Target Repository Layout

```text
novelist-app/
├── PLAN.md                 # this file
├── README.md               # run instructions (later)
├── .env.example
├── .gitignore
├── docker-compose.yml      # optional local orchestration (later)
│
├── backend/                # Python ADK agent service
│   ├── pyproject.toml      # or requirements.txt
│   ├── app/
│   │   ├── main.py         # ASGI entry (AG-UI / CopilotKit endpoint)
│   │   ├── agent.py        # root Novelist LlmAgent / workflow
│   │   ├── config.py       # env loading, locale, LLM factory
│   │   ├── llm/            # openai-compatible + gemini adapters
│   │   ├── workspace/      # list/create/load under WS_ROOT
│   │   ├── skills/         # ADK Tool wrappers → harness scripts
│   │   └── a2ui/           # catalog hints / bootstrap surfaces
│   └── tests/
│
├── frontend/               # React + Vite + CopilotKit
│   ├── package.json
│   ├── src/
│   │   ├── App.tsx
│   │   ├── pages/Landing.tsx
│   │   ├── workspace/      # tabs, session binding
│   │   ├── editor/         # Markdown tree + Monaco/CodeMirror
│   │   ├── chat/           # CopilotKit + A2UI surface host
│   │   └── api/            # REST for files/projects (non-agent)
│   └── …
│
├── engine/                 # canonical Novelist payload (copied, not symlinked)
│   ├── AGENTS.md           # from scaffold + root guidance adapted
│   ├── scaffold/           # plugins/novelist/assets/scaffold/
│   └── skills/             # all 9 skills (SKILL.md + scripts + refs)
│
├── ws/                     # runtime novel projects (gitignored contents)
│   └── .gitkeep
│
└── _ref/novelist/          # upstream reference only (do not runtime-import)
```

### Engine copy sources (`_ref/novelist` → `engine/`)

| Source | Destination |
| --- | --- |
| `plugins/novelist/assets/scaffold/` | `engine/scaffold/` |
| `plugins/novelist/skills/*` (9 skills) | `engine/skills/` |
| Scaffold `AGENTS.md` (+ app-specific adapter notes) | `engine/AGENTS.md` |

Runtime must **not** depend on `_ref/`. Keep `_ref/` as the upstream snapshot for diffs/upgrades.

---

## 4. Skill Inventory (all 9)

| Skill | Role in app | Harness |
| --- | --- | --- |
| `create-novel-project` | New workspace under `ws/<slug>/` | `create_novel_project.py` |
| `create-setting` | World / locations | skill scripts |
| `create-character` | Characters | skill scripts |
| `create-material` | Motifs, clues, seeds | skill scripts |
| `create-plot` | Plot threads | skill scripts |
| `novel-story-telling` | Chapters, continuity, drafting | skill scripts |
| `analytical-review` | Read-only review loop | skill scripts |
| `create-visual-asset` | Ported; **cover UX deferred** | skill scripts (provider optional) |
| `publish-novel` | EPUB build/validate | `build_epub.py` etc. |

Each skill becomes an ADK **Tool** (or toolset) that:

1. Resolves `--project-root` to the active workspace path.
2. Invokes the bundled Python script with the same CLI contract as CLI/TUI Novelist.
3. Returns stdout/stderr + resulting file paths for the agent and UI.

Preserve Novelist routing rules: do **not** silently inject analytical review into ordinary write/publish flows.

---

## 5. Core UX Flows

### 5.1 Landing

Two actions only:

1. **새로 시작하기** → title (optional) → create `ws/<slug>/` via scaffold → open workspace tab → auto-inject bootstrap prompt.
2. **불러오기** → list directories under `ws/` → open selected project in a new tab.

### 5.2 Bootstrap prompt (auto-inject)

Preferred Korean bootstrap (better than bare “뭐부터 해야해?”):

```text
앱 UI로 새 소설 워크스페이스를 방금 만들었어. 스캐폴드는 이미 ws/ 아래에 있고
제목도 채워져 있어. create-novel-project나 프로젝트 생성을 다시 제안하지 마.
list_workspace_tree와 project.md를 확인한 뒤, premise·장르·제약을 잡기 위한
질문과 선택지를 UI로 제안해 줘. 한국어로 진행하고, 내가 고르거나 답하면 바로
다음 단계(세계관/인물/플롯 중 적절한 것)로 이어가 줘.
```

Locale ≠ `ko` → same intent in the configured language.

### 5.3 Workspace (per tab)

- Top **tabs**: one tab = one project + one agent session (concurrent OK).
- Layout (single composition, not a dense dashboard):
  - **Left**: file tree (`project.md`, `characters/`, `chapters/`, …)
  - **Center**: Markdown editor (save to disk via backend file API)
  - **Right / bottom**: CopilotKit chat with **A2UI** surfaces for proposals
- Agent tools that mutate files should refresh the tree/editor (shared state or file-watch events).

### 5.4 Interaction loop (GUI)

```text
Agent proposal (A2UI form/choices)
  → User submits action
  → Skill / write tools run
  → Manuscript + sources update
  → Next A2UI proposal
```

Fall back to chat text only when a free-form answer is required.

---

## 6. Backend API Surface (non-agent)

Minimal REST alongside AG-UI:

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/projects` | List `ws/*` |
| `POST` | `/api/projects` | Create from scaffold (title, language) |
| `GET` | `/api/projects/:id/tree` | File tree |
| `GET/PUT` | `/api/projects/:id/files/*` | Read/write Markdown |
| `POST` | `/api/copilotkit` or AG-UI mount | Agent stream (per CopilotKit ADK middleware) |

Session binding: request/header or CopilotKit agent state carries `project_id` / absolute `project_root` so concurrent tabs do not cross-write.

---

## 7. Frontend Stack Notes

- **Vite + React + TypeScript**
- **CopilotKit** as AG-UI client; enable **A2UI v0.9.1** catalog on the provider
- Editor: **CodeMirror 6** or Monaco (prefer CodeMirror for Markdown weight)
- Styling: purposeful typography + atmospheric background; avoid generic “AI purple” / dashboard chrome on landing
- Landing brand signal: **novelist-app** as hero-level identity

---

## 8. Implementation Phases

### Phase 0 — Bootstrap repo
- Scaffold `backend/`, `frontend/`, `engine/`, `ws/`
- Copy skills + scaffold from `_ref/novelist` into `engine/`
- Add `.env.example`, `.gitignore` (`ws/*`, `.env`, `node_modules`, venv)
- Smoke: create project via harness CLI into `ws/demo/`

### Phase 1 — Workspace + file API
- List / create / load projects under `ws/`
- File tree + Markdown editor round-trip
- Landing page wired to create/load (no agent yet)

### Phase 2 — ADK agent + skills
- Python ADK agent with Novelist system prompt (`engine/AGENTS.md` + skill summaries)
- Register all 9 skills as tools → harness scripts
- LLM factory: `openai` | `gemini`
- Locale from `APP_LOCALE`

### Phase 3 — AG-UI + CopilotKit + A2UI
- Mount CopilotKit / AG-UI middleware against the ADK agent
- A2UI v0.9.1 catalog for novelist proposals (next-step choices, field forms, confirm publish, review disposition)
- Auto-inject bootstrap prompt on “새로 시작하기”
- Concurrent tabs: one AG-UI session per project

### Phase 4 — Writing loop polish
- Shared state: open file path, dirty flag, last skill result
- After skill writes: refresh tree + optionally open touched file
- analytical-review and publish-novel flows with A2UI confirmations
- `create-visual-asset` callable but **no cover studio UI** yet

### Phase 5 — Hardening
- Collision/`--force` safety aligned with Novelist scaffold rules
- Basic tests: project create, file CRUD, one skill subprocess, AG-UI smoke
- README: env setup, `uvicorn` + `vite` run, troubleshooting

### Follow-up (explicitly out of Phase 1–5 UI scope)
- Cover / illustration generation studio
- Multi-user auth and remote storage
- Go ADK (superseded by Python ADK decision)

---

## 9. Risks & Mitigations

| Risk | Mitigation |
| --- | --- |
| Skill scripts assume CLI cwd / absolute paths | Always pass absolute `--project-root`; run with `cwd=skill_dir` as documented |
| Concurrent tabs race on same project | Discourage duplicate tabs on same slug; file locks or last-write-wins + toast |
| A2UI catalog drift vs agent prompts | Pin A2UI **v0.9.1**; keep catalog + few-shots in `backend/app/a2ui/` |
| OpenAI-compatible quirks vs Gemini | Thin LLM adapter layer; one agent graph, two model backends |
| Heavy EPUB / review jobs block UI | Stream tool progress via AG-UI events; optional background task status |

---

## 10. Definition of Done (MVP)

- [ ] Landing: 새로 시작하기 / 불러오기
- [ ] Projects live under `ws/<slug>/` with Novelist scaffold shape
- [ ] Tabbed concurrent workspaces
- [ ] In-browser Markdown edit + save
- [ ] ADK Python agent with all 9 skills calling harness scripts
- [ ] Gemini **and** OpenAI-compatible selectable via env
- [ ] CopilotKit chat with A2UI v0.9.1 proposals
- [ ] New project auto-starts with bootstrap prompt
- [ ] Locale default `ko`, overridable
- [ ] `.env.example` documents `OPENAI_*`, Gemini, `APP_LOCALE`, `WS_ROOT`
- [ ] Cover generation UI not required

---

## 11. First Implementation Slice (when coding starts)

1. Copy `engine/` from `_ref/novelist`.
2. Backend: config + `POST/GET` projects + file read/write.
3. Frontend: landing + empty workspace shell + editor against file API.
4. Then agent + CopilotKit + A2UI (Phases 2–3).

---

## Appendix A — Clarified Requirements Log

| # | Topic | Decision |
| --- | --- | --- |
| 1 | Deployment | Local single-user; multi-user later |
| 2 | Storage | `./ws/<title-slug>/` |
| 3 | ADK language | **Python** (harness-friendly); all 9 skills |
| 4 | UI protocols | AG-UI + A2UI **v0.9.1** + CopilotKit |
| 5 | LLM | Gemini **or** OpenAI-compatible |
| 6 | UX | Korean default; concurrent tabs; in-browser editor; improved bootstrap OK |
| 7 | Brand / visuals | **novelist-app**; cover generation deferred |
