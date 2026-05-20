"""Application configuration via environment variables."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Do It For Me"
    app_env: str = "development"
    secret_key: str = "dev-secret-change-in-production"
    debug: bool = True
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    database_url: str = "sqlite+aiosqlite:///./data/do_it_for_me.db"

    jwt_secret_key: str = "jwt-dev-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    groq_api_key: str = ""
    gemini_api_key: str = ""
    llm_provider: Literal["groq", "gemini", "mock"] = "groq"
    llm_model: str = "llama-3.3-70b-versatile"

    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/v1/auth/google/callback"

    notion_api_key: str = ""
    slack_bot_token: str = ""
    zapier_webhook_url: str = ""

    encryption_key: str = "dev-encryption-key-32chars!!"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
