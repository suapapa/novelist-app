"""Tests for skill harness wiring (no live LLM calls)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import create_app
from app.skills import tools as skill_tools
from app.workspace import service


@pytest.fixture()
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    monkeypatch.setenv("WS_ROOT", str(tmp_path / "ws"))
    monkeypatch.setenv("APP_LOCALE", "ko")
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    get_settings.cache_clear()
    return Settings()


@pytest.fixture()
def client(settings: Settings) -> TestClient:
    get_settings.cache_clear()
    return TestClient(create_app(settings))


def test_agent_info_lists_tools(client: TestClient) -> None:
    res = client.get("/api/agent/info")
    assert res.status_code == 200
    body = res.json()
    assert body["skillCount"] == 9
    assert "write_character" in body["tools"]
    assert "publish_epub" in body["tools"]
    assert "load_skill_guide" in body["tools"]


def test_bootstrap_prompt_korean(client: TestClient) -> None:
    res = client.get("/api/agent/bootstrap-prompt")
    assert res.status_code == 200
    prompt = res.json()["prompt"]
    assert "premise" in prompt
    assert "create-novel-project" in prompt


def test_write_character_harness(settings: Settings) -> None:
    project = service.create_project(settings, "Harness Novel", "ko")
    payload = {
        "id": "char-test-hero",
        "name": "테스트 주인공",
        "role": "protagonist",
        "status": "draft",
        "tags": ["test"],
        "summary": "테스트용 인물",
    }
    # Inspect write_character required fields from script if this fails
    result = skill_tools.write_character(project.id, json.dumps(payload, ensure_ascii=False))
    assert "exit_code=" in result


def test_load_skill_guide() -> None:
    text = skill_tools.load_skill_guide("create-character")
    assert "Create Character" in text or "create-character" in text
