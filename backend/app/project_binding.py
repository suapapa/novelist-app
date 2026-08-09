"""Resolve the active novelist project id from AG-UI / ADK session state.

CopilotKit forwards `properties.projectId` and readable context, but the LLM
sometimes invents a placeholder UUID (notably the nil UUID) as `project_id`
for tool calls. Session-bound ids always win when present.
"""

from __future__ import annotations

from typing import Any, Mapping

NIL_PROJECT_ID = "00000000-0000-0000-0000-000000000000"
CONTEXT_STATE_KEY = "_ag_ui_context"


def is_placeholder_project_id(project_id: str | None) -> bool:
    if project_id is None:
        return True
    text = str(project_id).strip()
    if not text:
        return True
    return text.casefold() in {NIL_PROJECT_ID, "null", "none", "undefined"}


def _from_mapping(data: Mapping[str, Any] | None) -> str | None:
    if not data:
        return None
    for key in ("projectId", "project_id"):
        value = data.get(key)
        if isinstance(value, str) and not is_placeholder_project_id(value):
            return value.strip()
    return None


def _from_ag_ui_context(state: Mapping[str, Any]) -> str | None:
    raw = state.get(CONTEXT_STATE_KEY)
    if not isinstance(raw, list):
        return None
    for item in raw:
        if not isinstance(item, Mapping):
            continue
        value = item.get("value")
        if isinstance(value, Mapping):
            found = _from_mapping(value)
            if found:
                return found
        elif isinstance(value, str) and not is_placeholder_project_id(value):
            # Rare: readable value is the bare id string
            return value.strip()
    return None


def bound_project_id(state: Mapping[str, Any] | None) -> str | None:
    """Return the workspace project id bound on the AG-UI/ADK session, if any."""
    if not state:
        return None
    return _from_mapping(state) or _from_ag_ui_context(state)


def resolve_project_id(
    project_id: str | None,
    state: Mapping[str, Any] | None = None,
) -> str:
    """Prefer the session-bound project id; fall back to a non-placeholder arg."""
    bound = bound_project_id(state)
    if bound:
        return bound
    if project_id and not is_placeholder_project_id(project_id):
        return str(project_id).strip()
    raise ValueError(
        "No active projectId — open a workspace tab first, or pass the "
        "workspace folder name under ws/ (not a UUID)."
    )


def project_id_from_run_input(
    *,
    state: Mapping[str, Any] | None,
    forwarded_props: Mapping[str, Any] | None,
) -> str | None:
    """Extract projectId from RunAgentInput pieces for session state seeding."""
    return (
        _from_mapping(forwarded_props)
        or _from_mapping(state)
        or (bound_project_id(state) if state else None)
    )
