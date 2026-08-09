"""System instruction assembly for the Novelist agent."""

from __future__ import annotations

from pathlib import Path

from app.config import Settings

SKILL_NAMES = [
    "create-setting",
    "create-character",
    "create-material",
    "create-plot",
    "novel-story-telling",
    "analytical-review",
    "create-visual-asset",
    "publish-novel",
    "create-novel-project",
]

BOOTSTRAP_PROMPTS = {
    "ko": (
        "앱 UI로 새 소설 워크스페이스를 방금 만들었어. "
        "스캐폴드는 이미 `ws/` 아래에 있고 제목도 채워져 있어. "
        "`create-novel-project`나 프로젝트 생성을 다시 제안하지 마. "
        "`list_workspace_tree`와 `project.md`를 확인한 뒤, "
        "premise·장르·제약을 잡기 위한 질문과 선택지를 제안해 줘. "
        "한국어로 진행하고, 내가 고르거나 답하면 바로 다음 단계"
        "(세계관/인물/플롯 중 적절한 것)로 이어가 줘."
    ),
    "en": (
        "I just created a new novel workspace through the app UI. "
        "The scaffold already exists under `ws/` with the title filled in. "
        "Do not suggest or run create-novel-project again. "
        "Inspect with list_workspace_tree and project.md, then propose "
        "the questions and choices needed to lock premise, genre, and constraints. "
        "Continue in English, and after I answer move to the next suitable step "
        "(world, character, or plot)."
    ),
}


def bootstrap_prompt(locale: str) -> str:
    primary = locale.split("-")[0].lower()
    return BOOTSTRAP_PROMPTS.get(primary, BOOTSTRAP_PROMPTS["en"])


def _skill_index_lines() -> str:
    lines: list[str] = []
    for name in SKILL_NAMES:
        if name == "create-novel-project":
            lines.append(
                "- `create-novel-project` — rare; only when the author explicitly "
                "asks for a brand-new separate workspace and no active projectId "
                "is bound. Never use it for an already-open workspace."
            )
        else:
            lines.append(f"- `{name}` (use load_skill_guide before executing)")
    return "\n".join(lines)


def build_instruction(settings: Settings, project_id: str | None = None) -> str:
    agents_md = (settings.engine_root / "AGENTS.md").read_text(encoding="utf-8")
    skill_index = _skill_index_lines()
    locale = settings.app_locale
    if project_id:
        project_block = (
            f"Active project_id for tools: `{project_id}`.\n"
            "This workspace already exists under `ws/`. Pass this project_id to "
            "every workspace/skill tool call. Do not create another project."
        )
    else:
        project_block = (
            "CopilotKit properties/context normally supply the active `projectId` "
            "for the open workspace tab. Always use that projectId for tool calls.\n"
            "Project ids are `ws/<folder>` names (slugs), never UUIDs — do not invent "
            "`00000000-0000-0000-0000-000000000000` or any other UUID as project_id.\n"
            "The app UI (not you) scaffolds new novels under `ws/<slug>/` before "
            "chat starts. When a projectId is present — or the author says they "
            "just created / opened a project — treat the workspace as already "
            "initialized. Do not ask to create a project, do not list "
            "'프로젝트 생성' as step 1, and do not call `create_novel_project`.\n"
            "Only if there is truly no projectId and the author explicitly asks "
            "to create a separate new workspace may you use `create-novel-project`."
        )
    return f"""You are novelist-app, an agent-assisted novel writing partner.

Respond in locale `{locale}` unless the author requests another language.

## Host contract (novelist-app)

{project_block}

Orientation questions such as "뭘 해야 해?", "뭐부터?", "what should I do?",
or "how do we continue?" mean: inspect the existing workspace
(`list_workspace_tree`, read `project.md`), then continue the Writing Flow
from filling premise / genre / constraints in `project.md`, then world,
character, or plot as appropriate. Never restart from project creation.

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
