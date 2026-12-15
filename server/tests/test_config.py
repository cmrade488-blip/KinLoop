import pytest

from app.core.config import Settings, get_settings


def test_prod_requires_real_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "prod")
    monkeypatch.setenv("JWT_SECRET", "change-me")
    get_settings.cache_clear()
    with pytest.raises(RuntimeError):
        get_settings()
    get_settings.cache_clear()


def test_defaults() -> None:
    s = Settings()
    assert s.access_token_minutes == 15
    assert s.location_retention_days == 30
