"""LLM factory provider wiring."""

from __future__ import annotations

from app.config import Settings
from app.llm.factory import _is_deepseek, create_model


def test_is_deepseek_detects_base_url_and_model() -> None:
    assert _is_deepseek(
        Settings(OPENAI_BASE_URL="https://api.deepseek.com", OPENAI_MODEL="deepseek-v4-flash")
    )
    assert _is_deepseek(
        Settings(OPENAI_BASE_URL="https://api.openai.com/v1", OPENAI_MODEL="deepseek-v4-pro")
    )
    assert not _is_deepseek(
        Settings(OPENAI_BASE_URL="https://api.openai.com/v1", OPENAI_MODEL="gpt-4.1")
    )


def test_deepseek_disables_thinking(monkeypatch) -> None:
    captured: dict = {}

    class FakeLiteLlm:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    monkeypatch.setattr(
        "google.adk.models.lite_llm.LiteLlm",
        FakeLiteLlm,
    )
    settings = Settings(
        LLM_PROVIDER="openai",
        OPENAI_BASE_URL="https://api.deepseek.com",
        OPENAI_MODEL="deepseek-v4-flash",
        OPENAI_APIKEY="test-key",
    )
    create_model(settings)
    assert captured["extra_body"] == {"thinking": {"type": "disabled"}}
    assert captured["model"] == "openai/deepseek-v4-flash"
