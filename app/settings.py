from __future__ import annotations

from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict

from app import __version__


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    app_name: str = "User Registration API"
    app_version: str = __version__

    debug: bool = True

    postgres_user: str = "postgres"
    postgres_password: str = "password"
    postgres_db: str = "dailymotion_user_registration"
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    email_api_url: str = "http://localhost:8001/send"
    email_api_timeout_seconds: int = 5

    code_ttl_seconds: int = 60

    @property
    def database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:"
            f"{self.postgres_password}@"
            f"{self.postgres_host}:"
            f"{self.postgres_port}/"
            f"{self.postgres_db}"
        )


settings = Settings()
