"""AG-UI (CopilotKit) endpoint for the Novelist ADK agent."""

from __future__ import annotations

from typing import Any

from ag_ui.core import RunAgentInput
from ag_ui_adk import ADKAgent, add_adk_fastapi_endpoint
from fastapi import FastAPI, Request

from app.agent import build_novelist_agent
from app.config import Settings
from app.project_binding import project_id_from_run_input


async def _extract_project_state(request: Request, input_data: RunAgentInput) -> dict[str, Any]:
    """Seed session state with CopilotKit properties / agent state projectId."""
    del request  # available for future header-based binding
    forwarded = input_data.forwarded_props if isinstance(input_data.forwarded_props, dict) else {}
    state = input_data.state if isinstance(input_data.state, dict) else {}
    extracted: dict[str, Any] = {}

    project_id = project_id_from_run_input(state=state, forwarded_props=forwarded)
    if project_id:
        extracted["projectId"] = project_id

    open_path = forwarded.get("openPath", state.get("openPath"))
    if open_path is not None:
        extracted["openPath"] = open_path

    return extracted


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
    add_adk_fastapi_endpoint(
        app,
        agui_agent,
        path="/api/agui",
        extract_state_from_request=_extract_project_state,
    )
