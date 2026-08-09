"""AG-UI mount smoke tests (no live LLM)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import create_app


def test_agui_endpoint_registered(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("WS_ROOT", str(tmp_path / "ws"))
    get_settings.cache_clear()
    client = TestClient(create_app(Settings()))
    # Endpoint exists: wrong method/body should not 404
    res = client.post("/api/agui", json={})
    assert res.status_code != 404
