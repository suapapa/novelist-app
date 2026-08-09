"""Agent run helpers and lightweight chat endpoint (AG-UI arrives in Phase 3)."""

from __future__ import annotations

import uuid
from typing import Any

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import build_novelist_agent
from app.config import Settings
from app.prompts import bootstrap_prompt

_session_service = InMemorySessionService()


async def run_agent_turn(
    settings: Settings,
    *,
    project_id: str | None,
    message: str,
    session_id: str | None = None,
    user_id: str = "local-author",
) -> dict[str, Any]:
    agent = build_novelist_agent(settings, project_id=project_id)
    app_name = "novelist-app"
    sid = session_id or str(uuid.uuid4())

    session = await _session_service.get_session(app_name=app_name, user_id=user_id, session_id=sid)
    if session is None:
        await _session_service.create_session(app_name=app_name, user_id=user_id, session_id=sid)

    runner = Runner(agent=agent, app_name=app_name, session_service=_session_service)
    content = types.Content(role="user", parts=[types.Part(text=message)])

    texts: list[str] = []
    async for event in runner.run_async(user_id=user_id, session_id=sid, new_message=content):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if getattr(part, "text", None):
                    texts.append(part.text)

    return {
        "sessionId": sid,
        "projectId": project_id,
        "reply": "\n".join(texts).strip(),
    }


def default_bootstrap_message(settings: Settings) -> str:
    return bootstrap_prompt(settings.app_locale)
