"""Access JWTs (15 min, HS256) and opaque refresh tokens (30 days, stored hashed)."""

import hashlib
import hmac
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt

from app.core.config import Settings

ALGORITHM = "HS256"
# OAuth2 token_type claim value, not a secret.
_TOKEN_TYPE = "access"  # noqa: S105
# 384 bits of entropy from secrets.token_urlsafe; the raw value is never stored.
REFRESH_TOKEN_BYTES = 48


class InvalidAccessToken(Exception):
    """The presented access token is missing, malformed, expired or not an access token."""


def create_access_token(
    user_id: uuid.UUID,
    settings: Settings,
    *,
    expires_minutes: int | None = None,
) -> str:
    """Sign a short-lived access token. `expires_minutes` exists for tests and expiry checks."""
    now = datetime.now(UTC)
    minutes = settings.access_token_minutes if expires_minutes is None else expires_minutes
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "type": _TOKEN_TYPE,
        "iat": now,
        "exp": now + timedelta(minutes=minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=ALGORITHM)


def decode_access_token(token: str, settings: Settings) -> uuid.UUID:
    """Validate an access token and return the user id. Raises InvalidAccessToken."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[ALGORITHM],
            options={"require": ["exp", "iat", "sub"]},
        )
    except jwt.PyJWTError as exc:
        raise InvalidAccessToken("invalid access token") from exc
    if payload.get("type") != _TOKEN_TYPE:
        raise InvalidAccessToken("not an access token")
    sub = payload.get("sub")
    if not isinstance(sub, str):
        raise InvalidAccessToken("missing subject")
    try:
        return uuid.UUID(sub)
    except ValueError as exc:
        raise InvalidAccessToken("subject is not a uuid") from exc


def generate_refresh_token() -> tuple[str, str]:
    """Return a fresh (raw token, sha256 hex digest) pair. Only the digest is persisted."""
    raw = secrets.token_urlsafe(REFRESH_TOKEN_BYTES)
    return raw, hash_refresh_token(raw)


def hash_refresh_token(raw: str) -> str:
    """SHA-256 hex digest of a refresh token (the stored form)."""
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def verify_refresh_token(raw: str, token_hash: str) -> bool:
    """Constant-time comparison of a presented refresh token against the stored digest."""
    return hmac.compare_digest(hash_refresh_token(raw), token_hash)
