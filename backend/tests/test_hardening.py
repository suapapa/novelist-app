"""Additional path-safety and bootstrap tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import create_app
from app.prompts import bootstrap_prompt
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
    assert "premise" in bootstrap_prompt("ko")
    assert "premise" in bootstrap_prompt("en")
    assert "premise" in bootstrap_prompt("fr")  # falls back to en
