"""AG-UI (CopilotKit) endpoint for the Novelist ADK agent."""

from __future__ import annotations

from ag_ui_adk import ADKAgent, add_adk_fastapi_endpoint
from fastapi import FastAPI

from app.agent import build_novelist_agent
from app.config import Settings


def mount_agui(app: FastAPI, settings: Settings) -> None:
    """Expose Novelist agent over AG-UI at /api/agui."""
    novelist = build_novelist_agent(settings, project_id=None)
    agui_agent = ADKAgent(
        adk_agent=novelist,
        app_name="novelist-app",
        user_id="local-author",
        session_timeout_seconds=3600,
        use_in_memory_services=True,
        a2ui={"inject_a2ui_tool": True},
    )
    add_adk_fastapi_endpoint(app, agui_agent, path="/api/agui")
