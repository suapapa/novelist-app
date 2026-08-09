"""Novelist ADK agent factory."""

from __future__ import annotations

from google.adk.agents import LlmAgent

from app.config import Settings, get_settings
from app.llm import create_model
from app.prompts import build_instruction
from app.skills.tools import build_skill_tools


def build_novelist_agent(
    settings: Settings | None = None,
    *,
    project_id: str | None = None,
) -> LlmAgent:
    settings = settings or get_settings()
    return LlmAgent(
        name="novelist",
        model=create_model(settings),
        description="Agent-assisted novel writing with Novelist skills.",
        instruction=build_instruction(settings, project_id=project_id),
        tools=build_skill_tools(),
    )
