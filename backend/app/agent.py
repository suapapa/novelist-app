"""Novelist ADK agent factory."""

from __future__ import annotations

from google.adk.agents import LlmAgent
from google.adk.agents.readonly_context import ReadonlyContext

from app.config import Settings, get_settings
from app.llm import create_model
from app.project_binding import bound_project_id
from app.prompts import build_instruction
from app.skills.tools import build_skill_tools


def _instruction_provider(settings: Settings):
    def provide(ctx: ReadonlyContext) -> str:
        project_id = bound_project_id(getattr(ctx, "state", None))
        return build_instruction(settings, project_id=project_id)

    return provide


def build_novelist_agent(
    settings: Settings | None = None,
    *,
    project_id: str | None = None,
) -> LlmAgent:
    settings = settings or get_settings()
    # When project_id is known up-front (REST chat), bake it into a static
    # instruction. AG-UI runs with project_id=None and resolves from session
    # state via InstructionProvider on each turn.
    if project_id:
        instruction: str | object = build_instruction(settings, project_id=project_id)
    else:
        instruction = _instruction_provider(settings)
    return LlmAgent(
        name="novelist",
        model=create_model(settings),
        description="Agent-assisted novel writing with Novelist skills.",
        instruction=instruction,
        tools=build_skill_tools(),
    )
