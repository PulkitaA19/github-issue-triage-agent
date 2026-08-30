import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"


class Settings(BaseSettings):
    groq_api_key: str
    groq_model: str = "qwen/qwen3.8-27b"
    webhook_secret: str = "dev_webhook_secret_key"
    app_env: str = "development"
    port: int = 8000

    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()