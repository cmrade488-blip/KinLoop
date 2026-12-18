"""Alembic migrations must run up and down on an empty database (server-ci gate)."""

import asyncio
import os
from pathlib import Path
from typing import Any

import asyncpg
from alembic import command
from alembic.config import Config
from sqlalchemy import text
from sqlalchemy.engine.url import make_url
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.core.config import get_settings

MIGRATION_DB = "kinloop_migration_test"
APP_TABLES = ("users", "email_verifications", "refresh_tokens", "devices", "audit_logs")
_ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def _admin_params(database_url: str) -> dict[str, Any]:
    """Connection kwargs for the `postgres` maintenance database, derived from DATABASE_URL."""
    url = make_url(database_url).set(database="postgres")
    return {
        "host": url.host,
        "port": url.port or 5432,
        "user": url.username,
        "password": url.password,
        "database": "postgres",
    }


async def _table_names(engine: AsyncEngine) -> set[str]:
    async with engine.connect() as connection:
        rows = await connection.execute(
            text(
                "SELECT table_name FROM information_schema.tables " "WHERE table_schema = 'public'"
            )
        )
        return {row[0] for row in rows}


async def test_migration_up_then_down_then_up_again() -> None:
    """Upgrade, downgrade and re-upgrade against a freshly created empty database."""
    settings = get_settings()
    # str(URL) hides the password (renders "***"); render_as_string keeps it.
    migration_url = (
        make_url(settings.database_url)
        .set(database=MIGRATION_DB)
        .render_as_string(hide_password=False)
    )

    admin = await asyncpg.connect(**_admin_params(settings.database_url))
    try:
        await admin.execute(f'DROP DATABASE IF EXISTS "{MIGRATION_DB}" WITH (FORCE)')
        await admin.execute(f'CREATE DATABASE "{MIGRATION_DB}"')
    finally:
        await admin.close()

    previous_url = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = migration_url
    get_settings.cache_clear()
    config = Config(str(_ALEMBIC_INI))
    engine = create_async_engine(migration_url)
    try:
        # Empty database -> upgrade.
        await asyncio.to_thread(command.upgrade, config, "head")
        tables = await _table_names(engine)
        assert set(APP_TABLES) <= tables, f"missing after upgrade: {set(APP_TABLES) - tables}"
        assert "alembic_version" in tables

        # Downgrade removes every table this revision created.
        await asyncio.to_thread(command.downgrade, config, "base")
        tables = await _table_names(engine)
        leftover = set(APP_TABLES) & tables
        assert not leftover, f"still present after downgrade: {leftover}"

        # And it is re-runnable from empty.
        await asyncio.to_thread(command.upgrade, config, "head")
        tables = await _table_names(engine)
        assert set(APP_TABLES) <= tables, f"missing after re-upgrade: {set(APP_TABLES) - tables}"
    finally:
        await engine.dispose()
        if previous_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = previous_url
        get_settings.cache_clear()

        admin = await asyncpg.connect(**_admin_params(settings.database_url))
        try:
            await admin.execute(f'DROP DATABASE IF EXISTS "{MIGRATION_DB}" WITH (FORCE)')
        finally:
            await admin.close()
