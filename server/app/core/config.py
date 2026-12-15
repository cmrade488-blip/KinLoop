from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment variables or server/.env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"
    app_name: str = "KinLoop API"
    app_version: str = "0.1.0"
    log_level: str = "INFO"

    database_url: str = "postgresql+asyncpg://kinloop:kinloop_dev_only@db:5432/kinloop"
    redis_url: str = "redis://redis:6379/0"

    jwt_secret: str = Field(default="change-me", repr=False)
    access_token_minutes: int = 15
    refresh_token_days: int = 30

    fcm_credentials_path: str = "./secrets/fcm.json"
    update_manifest_dir: str = "./releases"
    location_retention_days: int = 30

    @property
    def is_prod(self) -> bool:
        return self.app_env == "prod"


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.is_prod and settings.jwt_secret == "change-me":  # noqa: S105
        raise RuntimeError("JWT_SECRET must be set in production")
    return settings
