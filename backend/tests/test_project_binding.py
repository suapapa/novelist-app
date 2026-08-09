"""Tests for projectId session binding / nil-UUID rejection."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.config import Settings, get_settings
from app.project_binding import (
    NIL_PROJECT_ID,
    bound_project_id,
    is_placeholder_project_id,
    project_id_from_run_input,
    resolve_project_id,
)
from app.skills import tools as skill_tools
from app.workspace import service


@pytest.fixture()
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    monkeypatch.setenv("WS_ROOT", str(tmp_path / "ws"))
    monkeypatch.setenv("APP_LOCALE", "ko")
    get_settings.cache_clear()
    return Settings()


def test_nil_uuid_is_placeholder() -> None:
    assert is_placeholder_project_id(NIL_PROJECT_ID)
    assert is_placeholder_project_id("")
    assert is_placeholder_project_id(None)
    assert not is_placeholder_project_id("demo")


def test_bound_from_state_and_context() -> None:
    assert bound_project_id({"projectId": "demo"}) == "demo"
    assert bound_project_id({"project_id": "my-novel"}) == "my-novel"
    assert (
        bound_project_id(
            {
                "_ag_ui_context": [
                    {
                        "description": "Active novelist workspace",
                        "value": {"projectId": "하이스쿨-디텍티브"},
                    }
                ]
            }
        )
        == "하이스쿨-디텍티브"
    )


def test_resolve_prefers_bound_over_nil_uuid() -> None:
    assert (
        resolve_project_id(NIL_PROJECT_ID, {"projectId": "demo"}) == "demo"
    )
    assert resolve_project_id("wrong-guess", {"projectId": "demo"}) == "demo"
    assert resolve_project_id("solo-novel", None) == "solo-novel"
    with pytest.raises(ValueError, match="No active projectId"):
        resolve_project_id(NIL_PROJECT_ID, None)


def test_project_id_from_forwarded_props() -> None:
    assert (
        project_id_from_run_input(
            state={},
            forwarded_props={"projectId": "demo", "openPath": "project.md"},
        )
        == "demo"
    )


def test_list_workspace_tree_overrides_nil_uuid(settings: Settings) -> None:
    project = service.create_project(settings, "Bound Novel", "ko")

    class FakeCtx:
        state = {"projectId": project.id}

    tree = skill_tools.list_workspace_tree(NIL_PROJECT_ID, tool_context=FakeCtx())  # type: ignore[arg-type]
    assert "project.md" in tree
