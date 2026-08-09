"""Tests for workspace service and API."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.workspace import service


@pytest.fixture()
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    repo = Path(__file__).resolve().parents[2]
    # Point WS_ROOT at temp while keeping engine at real repo engine/
    monkeypatch.setenv("WS_ROOT", str(tmp_path / "ws"))
    monkeypatch.setenv("APP_LOCALE", "ko")
    get_settings = __import__("app.config", fromlist=["get_settings"]).get_settings
    get_settings.cache_clear()
    s = Settings()
    # Ensure engine_root still resolves via REPO_ROOT
    assert (repo / "engine").is_dir() or (repo.parent / "engine").is_dir()
    return s


@pytest.fixture()
def client(settings: Settings) -> TestClient:
    from app.config import get_settings

    get_settings.cache_clear()
    app = create_app(settings)
    return TestClient(app)


def test_create_list_and_file_roundtrip(client: TestClient, settings: Settings) -> None:
    # Skip if engine not available relative to backend package parents
    engine = settings.engine_root
    if not (engine / "skills" / "create-novel-project" / "scripts" / "create_novel_project.py").is_file():
        pytest.skip("engine payload not present")

    created = client.post("/api/projects", json={"title": "바다의 서재", "language": "ko"})
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["id"] == "바다의-서재"
    project_id = body["id"]

    listed = client.get("/api/projects")
    assert listed.status_code == 200
    ids = [p["id"] for p in listed.json()["projects"]]
    assert project_id in ids

    tree = client.get(f"/api/projects/{project_id}/tree")
    assert tree.status_code == 200
    assert tree.json()["tree"]["type"] == "directory"

    read = client.get(f"/api/projects/{project_id}/files/project.md")
    assert read.status_code == 200
    assert "type: project" in read.json()["content"] or "project" in read.json()["content"].lower()

    write = client.put(
        f"/api/projects/{project_id}/files/project.md",
        json={"content": read.json()["content"] + "\n\n<!-- edited -->\n"},
    )
    assert write.status_code == 200
    again = client.get(f"/api/projects/{project_id}/files/project.md")
    assert "<!-- edited -->" in again.json()["content"]


def test_slugify() -> None:
    assert service.slugify_title("Hello World!") == "hello-world"
    assert service.slugify_title("  ") == "untitled-novel"
