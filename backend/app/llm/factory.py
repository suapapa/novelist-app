"""LLM model factory for Gemini and OpenAI-compatible providers."""

from __future__ import annotations

import os
from typing import Any

from app.config import Settings


def configure_provider_env(settings: Settings) -> None:
    """Map app env names onto common SDK env vars."""
    if settings.openai_apikey:
        os.environ.setdefault("OPENAI_API_KEY", settings.openai_apikey)
    if settings.openai_base_url:
        os.environ.setdefault("OPENAI_API_BASE", settings.openai_base_url)
        os.environ.setdefault("OPENAI_BASE_URL", settings.openai_base_url)
    if settings.gemini_api_key:
        os.environ.setdefault("GOOGLE_API_KEY", settings.gemini_api_key)
        os.environ.setdefault("GEMINI_API_KEY", settings.gemini_api_key)


def _is_deepseek(settings: Settings) -> bool:
    base = (settings.openai_base_url or "").lower()
    model = (settings.openai_model or "").lower()
    return "deepseek" in base or "deepseek" in model


def create_model(settings: Settings) -> Any:
    """Return an ADK model object (string for Gemini, LiteLlm otherwise)."""
    configure_provider_env(settings)
    provider = settings.llm_provider.strip().lower()

    if provider == "gemini":
        return settings.gemini_model

    if provider in {"openai", "openai-compatible", "open_ai"}:
        from google.adk.models.lite_llm import LiteLlm

        model_name = settings.openai_model
        if not model_name.startswith(("openai/", "hosted_vllm/", "ollama/")):
            model_name = f"openai/{model_name}"

        kwargs: dict[str, Any] = {
            "model": model_name,
            "api_base": settings.openai_base_url or None,
            "api_key": settings.openai_apikey or None,
        }
        # DeepSeek V4 enables thinking by default; thinking rejects tool_choice
        # values like "required" that AG-UI/A2UI sends → HTTP 400.
        if _is_deepseek(settings):
            kwargs["extra_body"] = {"thinking": {"type": "disabled"}}

        return LiteLlm(**kwargs)

    raise ValueError(f"unsupported LLM_PROVIDER: {settings.llm_provider}")
