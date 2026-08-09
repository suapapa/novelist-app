"""System instruction assembly for the Novelist agent."""

from __future__ import annotations

from pathlib import Path

from app.config import Settings

SKILL_NAMES = [
    "create-novel-project",
    "create-setting",
    "create-character",
    "create-material",
    "create-plot",
    "novel-story-telling",
    "analytical-review",
    "create-visual-asset",
    "publish-novel",
]

BOOTSTRAP_PROMPTS = {
    "ko": (
        "새 소설 프로젝트를 방금 만들었어. 지금 워크스페이스 상태를 확인하고, "
        "premise·장르·제약을 잡기 위해 나에게 필요한 질문과 선택지를 제안해 줘. "
        "한국어로 진행하고, 내가 고르거나 답하면 바로 다음 단계"
        "(세계관/인물/플롯 중 적절한 것)로 이어가 줘."
    ),
    "en": (
        "I just created a new novel project. Inspect the workspace, then propose "
        "the questions and choices needed to lock premise, genre, and constraints. "
        "Continue in English, and after I answer move to the next suitable step "
        "(world, character, or plot)."
    ),
}


def bootstrap_prompt(locale: str) -> str:
    primary = locale.split("-")[0].lower()
    return BOOTSTRAP_PROMPTS.get(primary, BOOTSTRAP_PROMPTS["en"])


def build_instruction(settings: Settings, project_id: str | None = None) -> str:
    agents_md = (settings.engine_root / "AGENTS.md").read_text(encoding="utf-8")
    skill_index = "\n".join(f"- `{name}` (use load_skill_guide before executing)" for name in SKILL_NAMES)
    locale = settings.app_locale
    project_line = (
        f"Active project_id for tools: `{project_id}`."
        if project_id
        else "Ask for or create a project_id before writing files."
    )
    return f"""You are novelist-app, an agent-assisted novel writing partner.

Respond in locale `{locale}` unless the author requests another language.

{project_line}

When CopilotKit/context provides an active project_id, always pass that same
project_id to every workspace/skill tool call.

Prefer proposing next steps as interactive A2UI surfaces (via generate_a2ui)
with clear choices and short forms, instead of long plain-text questionnaires.
Fall back to chat text only for free-form answers.

After any skill or write_workspace_file success, call frontend tools
`refresh_workspace_ui` and, when useful, `open_workspace_file` so the author
sees the new Markdown immediately.

For publish-novel or destructive overwrite (--force), confirm with the author
via A2UI choices before running the harness.

Follow the Novelist operating contract below. Use harness tools to write
canonical Markdown sources; do not invent alternate directory layouts.

Do not silently inject analytical-review into ordinary drafting or publish flows.
Invoke analytical-review only when the author asks for critique/review, or when
they explicitly request a fully autonomous plan-to-publish workflow.

Cover / illustration studio UX is deferred; invoke_image_provider is optional.

Available skills:
{skill_index}

--- BEGIN AGENTS.md ---
{agents_md}
--- END AGENTS.md ---
"""


def read_skill_excerpt(settings: Settings, skill_name: str, limit: int = 2000) -> str:
    path: Path = settings.engine_root / "skills" / skill_name / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    return text[:limit]
