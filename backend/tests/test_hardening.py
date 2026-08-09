"""Additional path-safety and bootstrap tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import create_app
from app.prompts import bootstrap_prompt, build_instruction
from app.workspace import service


@pytest.fixture()
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    monkeypatch.setenv("WS_ROOT", str(tmp_path / "ws"))
    monkeypatch.setenv("APP_LOCALE", "ko")
    get_settings.cache_clear()
    return Settings()


@pytest.fixture()
def client(settings: Settings) -> TestClient:
    get_settings.cache_clear()
    return TestClient(create_app(settings))


def test_path_traversal_rejected(client: TestClient, settings: Settings) -> None:
    project = service.create_project(settings, "Safe Novel", "ko")
    res = client.get(f"/api/projects/{project.id}/files/../project.md")
    assert res.status_code in {400, 404}


def test_duplicate_project_conflict(client: TestClient, settings: Settings) -> None:
    first = client.post("/api/projects", json={"title": "Same Title", "language": "ko"})
    assert first.status_code == 201
    second = client.post("/api/projects", json={"title": "Same Title", "language": "ko"})
    assert second.status_code == 409


def test_bootstrap_locales() -> None:
    ko = bootstrap_prompt("ko")
    en = bootstrap_prompt("en")
    assert "premise" in ko
    assert "create-novel-project" in ko
    assert "하지 마" in ko
    assert "premise" in en
    assert "Do not suggest" in en
    assert "premise" in bootstrap_prompt("fr")  # falls back to en


def test_instruction_does_not_ask_to_create_when_unbound(settings: Settings) -> None:
    text = build_instruction(settings, project_id=None)
    assert "Ask for or create a project_id" not in text
    assert "Do not ask to create a project" in text
    assert "create-novel-project" in text


def test_instruction_binds_active_project(settings: Settings) -> None:
    text = build_instruction(settings, project_id="my-novel")
    assert "my-novel" in text
    assert "Do not create another project" in text
