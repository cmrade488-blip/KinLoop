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

    # Email verification codes (OTP)
    otp_ttl_minutes: int = 10
    otp_max_attempts: int = 5

    # Email delivery: "console" logs the code at DEBUG in dev only, "smtp" sends mail.
    email_backend: str = "console"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = Field(default="", repr=False)
    smtp_from: str = "KinLoop <no-reply@kinloop.local>"
    smtp_starttls: bool = True

    # Rate limiting (Redis, fixed window). Keyed per IP and per email.
    rate_limit_enabled: bool = True
    rate_limit_window_seconds: int = 3600
    rate_limit_signup_ip: int = 10
    rate_limit_signup_email: int = 5
    rate_limit_login_ip: int = 20
    rate_limit_login_email: int = 10
    rate_limit_verify_ip: int = 30
    rate_limit_verify_email: int = 15
    rate_limit_refresh_ip: int = 60

    # Device request signing (M1 slice 2)
    device_signature_window_seconds: int = 300  # X-Timestamp must be within +/- this
    device_nonce_ttl_seconds: int = 600  # replay window for X-Nonce (Redis SET NX)
    idempotency_ttl_seconds: int = 86400  # how long an Idempotency-Key maps to its device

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
