"""Application settings loaded from environment / .env."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(REPO_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_locale: str = Field(default="ko", alias="APP_LOCALE")
    ws_root: str = Field(default="./ws", alias="WS_ROOT")
    backend_host: str = Field(default="127.0.0.1", alias="BACKEND_HOST")
    backend_port: int = Field(default=8000, alias="BACKEND_PORT")

    llm_provider: str = Field(default="openai", alias="LLM_PROVIDER")

    openai_apikey: str = Field(default="", alias="OPENAI_APIKEY")
    openai_base_url: str = Field(default="https://api.openai.com/v1", alias="OPENAI_BASE_URL")
    openai_model: str = Field(default="gpt-4.1", alias="OPENAI_MODEL")

    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-2.5-flash", alias="GEMINI_MODEL")

    @property
    def repo_root(self) -> Path:
        return REPO_ROOT

    @property
    def engine_root(self) -> Path:
        return REPO_ROOT / "engine"

    @property
    def workspace_root(self) -> Path:
        root = Path(self.ws_root)
        if not root.is_absolute():
            root = REPO_ROOT / root
        return root.resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()
