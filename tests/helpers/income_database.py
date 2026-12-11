"""Provision a real PostgreSQL for integration tests from the pf-db SQL sources.

``PF_SVC_INCOME_DATABASE_URL`` wins when set (it must point at a disposable
database). Otherwise a ``postgres:16`` container is started with testcontainers
and loaded with ``db/01_schema.sql`` and ``db/02_seed_base.sql`` from the
``pf-db`` checkout (``PF_DB_PATH``, default: the sibling ``../pf-db``). The
schema is never derived from the ORM metadata.
"""

import asyncio
import os
from collections.abc import Callable
from pathlib import Path

import asyncpg

DATABASE_URL_ENV = "PF_SVC_INCOME_DATABASE_URL"
_SQL_FILES = ("01_schema.sql", "02_seed_base.sql")
_POSTGRES_IMAGE = "postgres:16-alpine"


class IntegrationDatabaseUnavailable(RuntimeError):
    """Raised when no real PostgreSQL can be provisioned."""


def pf_db_path() -> Path:
    """Resolve the pf-db checkout that owns the schema."""
    configured = os.getenv("PF_DB_PATH")
    base = Path(configured) if configured else Path(__file__).parents[3] / "pf-db"
    return base if base.is_absolute() else (Path.cwd() / base).resolve()


def _read_sql_sources() -> list[str]:
    """Read the pf-db schema and base seed scripts."""
    root = pf_db_path() / "db"
    missing = [name for name in _SQL_FILES if not (root / name).is_file()]
    if missing:
        raise IntegrationDatabaseUnavailable(
            f"pf-db SQL sources not found in {root}: {', '.join(missing)}"
        )
    return [(root / name).read_text(encoding="utf-8") for name in _SQL_FILES]


async def _apply_sql(database_url: str, scripts: list[str]) -> None:
    """Execute each SQL script against the disposable database."""
    connection = await asyncpg.connect(database_url.replace("+asyncpg", "", 1))
    try:
        for script in scripts:
            await connection.execute(script)
    finally:
        await connection.close()


def start_database() -> tuple[str, Callable[[], None]]:
    """Return ``(sqlalchemy_asyncpg_url, stop)`` for a real PostgreSQL."""
    configured = os.getenv(DATABASE_URL_ENV)
    if configured:
        return configured, lambda: None
    scripts = _read_sql_sources()
    try:
        try:
            from testcontainers.community.postgres import PostgresContainer
        except ImportError:  # testcontainers < 4.15 only ships the old path
            from testcontainers.postgres import PostgresContainer

        container = PostgresContainer(_POSTGRES_IMAGE, driver="asyncpg")
        container.start()
    except Exception as error:  # noqa: BLE001
        raise IntegrationDatabaseUnavailable(
            f"cannot start a disposable PostgreSQL: {error!r}"
        ) from error
    url = container.get_connection_url()
    try:
        asyncio.run(_apply_sql(url, scripts))
    except Exception:
        container.stop()
        raise
    return url, container.stop
