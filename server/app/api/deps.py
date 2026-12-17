"""Shared FastAPI dependencies: database session, Redis, auth and rate limiting."""

import json
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import Depends, Request
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.errors import ApiError
from app.db import get_session
from app.models import User
from app.services.auth import normalise_email
from app.services.email import EmailSender, build_email_sender
from app.services.rate_limit import hit
from app.services.tokens import InvalidAccessToken, decode_access_token

_BEARER_CHALLENGE = {"WWW-Authenticate": "Bearer"}
# Not a secret: the shared error text for rejected access tokens.
_INVALID_TOKEN_MESSAGE = "Invalid or expired access token."  # noqa: S105

_redis: Redis | None = None


def _build_redis() -> Redis:
    return Redis.from_url(get_settings().redis_url, decode_responses=True)


async def get_redis() -> Redis:
    """Process-wide async Redis client (closed by close_redis at shutdown/tests)."""
    global _redis
    if _redis is None:
        _redis = _build_redis()
    return _redis


async def close_redis() -> None:
    global _redis
    if _redis is not None:
        await _redis.aclose()
        _redis = None


def get_email_sender(settings: Settings = Depends(get_settings)) -> EmailSender:
    return build_email_sender(settings)


async def get_current_user(
    request: Request,
    settings: Settings = Depends(get_settings),
    session: AsyncSession = Depends(get_session),
) -> User:
    """Validate the bearer access token and load the user it belongs to."""
    scheme, _, value = request.headers.get("Authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not value.strip():
        raise ApiError(
            401,
            "unauthorized",
            "Missing bearer access token.",
            headers=_BEARER_CHALLENGE,
        )
    try:
        user_id = decode_access_token(value.strip(), settings)
    except InvalidAccessToken as exc:
        raise ApiError(
            401, "unauthorized", _INVALID_TOKEN_MESSAGE, headers=_BEARER_CHALLENGE
        ) from exc
    user = await session.get(User, user_id)
    if user is None or user.disabled_at is not None:
        raise ApiError(401, "unauthorized", _INVALID_TOKEN_MESSAGE, headers=_BEARER_CHALLENGE)
    return user


RateLimitDependency = Callable[..., Awaitable[None]]


def rate_limit(scope: str) -> RateLimitDependency:
    """Per-IP and per-email fixed-window limiter for one endpoint scope.

    The email is read from the JSON body when present; a malformed body only
    removes the per-email key, the per-IP key always applies.
    """

    async def dependency(
        request: Request,
        settings: Settings = Depends(get_settings),
        redis: Redis = Depends(get_redis),
    ) -> None:
        if not settings.rate_limit_enabled:
            return
        window = settings.rate_limit_window_seconds
        ip = request.client.host if request.client else "unknown"
        await _enforce(
            redis,
            key=f"rl:{scope}:ip:{ip}",
            limit=_limit(settings, scope, "ip"),
            window=window,
        )
        email = await _email_from_body(request)
        if email is not None:
            await _enforce(
                redis,
                key=f"rl:{scope}:email:{email}",
                limit=_limit(settings, scope, "email"),
                window=window,
            )

    return dependency


def _limit(settings: Settings, scope: str, kind: str) -> int:
    return int(getattr(settings, f"rate_limit_{scope}_{kind}"))


async def _enforce(redis: Redis, *, key: str, limit: int, window: int) -> None:
    retry_after = await hit(redis, key, limit, window)
    if retry_after is not None:
        raise ApiError(
            429,
            "rate_limited",
            "Too many requests. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )


async def _email_from_body(request: Request) -> str | None:
    try:
        raw = await request.body()
        data: Any = json.loads(raw) if raw else None
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    email = data.get("email")
    if not isinstance(email, str) or not email.strip():
        return None
    return normalise_email(email)
