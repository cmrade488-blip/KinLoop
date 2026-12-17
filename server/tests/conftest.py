"""Shared fixtures: a real PostgreSQL database and a real Redis server, as in CI.

There is no SQLite and no fake Redis: `server-ci` starts both as service containers
and runs `alembic upgrade head` before pytest. Locally the same works against
docker-compose (`make dev`) with DATABASE_URL/REDIS_URL pointed at it.
"""

from collections.abc import AsyncIterator, Iterator

import httpx
import pytest
from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from support import RecordingSender

from app.api.deps import close_redis, get_email_sender, get_redis
from app.core.config import Settings, get_settings
from app.db import dispose_engine, get_engine
from app.main import create_app

_TABLES = '"audit_logs", "devices", "refresh_tokens", "email_verifications", "users"'
_MIGRATE_HINT = (
    "Test database has no schema. Run `alembic upgrade head` in server/ first "
    "(server-ci runs migrations before pytest)."
)


@pytest.fixture()
def settings() -> Settings:
    return get_settings()


@pytest.fixture()
def app() -> FastAPI:
    return create_app()


@pytest.fixture()
async def client(app: FastAPI) -> AsyncIterator[httpx.AsyncClient]:
    """ASGI client that runs the app in the test's own event loop."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as async_client:
        yield async_client


@pytest.fixture()
async def db() -> AsyncIterator[AsyncSession]:
    session_factory = async_sessionmaker(get_engine(), expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest.fixture()
def sender(app: FastAPI) -> Iterator[RecordingSender]:
    """Replaces the configured email backend with an in-memory recorder."""
    recorder = RecordingSender()
    app.dependency_overrides[get_email_sender] = lambda: recorder
    yield recorder
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
async def reset_state() -> AsyncIterator[None]:
    """Every test starts with empty tables and no rate-limit counters."""
    engine = get_engine()
    try:
        async with engine.begin() as conn:
            await conn.execute(text(f"TRUNCATE TABLE {_TABLES} RESTART IDENTITY CASCADE"))
    except OperationalError as exc:
        raise RuntimeError(_MIGRATE_HINT) from exc
    redis = await get_redis()
    # Rate-limit counters, signature nonces and idempotency keys all live here.
    await redis.flushdb()
    yield
    await close_redis()
    await dispose_engine()
