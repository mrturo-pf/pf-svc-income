"""Fixtures wiring the FastAPI app to a real PostgreSQL with two seeded users."""

from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from functools import partial

import pytest
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from helpers.ownership_db import IncomeDb, UserRows, seed_user
from payroll.interfaces.api import dependencies
from payroll.interfaces.api.main import app
from payroll.interfaces.session import open_transactional_session


class StubMarketData:
    """Market-data double that only publishes a flat UF value."""

    async def get_exchange_rate_value(
        self, currency_code: str, rate_date: date
    ) -> Decimal | None:
        """Return a flat UF value and nothing else."""
        return Decimal("39000") if currency_code == "UF" else None

    async def get_exchange_rate_values(self, pairs):
        """Return the flat UF value for UF pairs."""
        return {pair: await self.get_exchange_rate_value(*pair) for pair in pairs}

    async def get_economic_index_value(
        self, code: str, period_year: int, period_month: int
    ) -> Decimal | None:
        """Return no economic index."""
        return None

    async def get_economic_index_values(self, pairs):
        """Return no economic indexes."""
        return {pair: None for pair in pairs}

    async def get_latest_economic_index(self, code: str):
        """Return no economic index."""
        return None


class NoTaxBracket:
    """Tax-bracket double that finds no bracket."""

    async def get_income_tax_bracket(self, payment_date, taxable_base_utm):
        """Return no bracket."""
        return None


@pytest.fixture
def db(income_database_url: str) -> IncomeDb:
    """Return a raw-SQL facade over the real PostgreSQL."""
    return IncomeDb(income_database_url)


@pytest.fixture
def users(db: IncomeDb) -> Iterator[tuple[UserRows, UserRows]]:
    """Seed users A and B with a full set of owned rows; purge them afterwards."""
    user_a = seed_user(db, "a")
    user_b = seed_user(db, "b")
    try:
        yield user_a, user_b
    finally:
        db.purge_users([user_a.user_id, user_b.user_id])


@pytest.fixture
def db_app(income_database_url: str, monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    """Point the real app at the test database with stubbed outbound HTTP."""
    # NullPool: TestClient runs each request in its own event loop.
    engine = create_async_engine(income_database_url, poolclass=NullPool)
    monkeypatch.setattr(
        dependencies,
        "SessionLocal",
        async_sessionmaker(engine, expire_on_commit=False),
    )
    monkeypatch.setattr(
        dependencies,
        "open_transactional_session",
        partial(open_transactional_session, engine),
    )
    monkeypatch.setattr(dependencies, "get_market_data_repository", StubMarketData)
    monkeypatch.setattr(dependencies, "get_income_tax_bracket_client", NoTaxBracket)
    return app
