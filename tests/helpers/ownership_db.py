"""Raw-SQL seeding and inspection helpers for real-PostgreSQL ownership tests."""

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, TypeVar
from uuid import uuid4

import asyncpg

_T = TypeVar("_T")

# Child-first so every FK is respected when a test world is torn down.
_OWNED_TABLES_CHILD_FIRST = (
    "INC_PAY_PRD_COMP",
    "INC_PAY_PRD_HLTH",
    "INC_PAY_ITEM",
    "INC_PAYROLL",
    "INC_EMP_CONT",
    "INC_PAY_PDF_TEMPLATE",
    "INC_EMPLOYER",
    "INC_COMP_PLAN",
    "INC_PENS_PLAN",
    "INC_HLTH_PLAN",
)

# The ten user-owned tables in pf-db's final schema; INC_PAY_CONCEPT is global.
OWNED_TABLES = frozenset(_OWNED_TABLES_CHILD_FIRST)


class IncomeDb:
    """Tiny synchronous facade over asyncpg for seeding and assertions."""

    def __init__(self, sqlalchemy_url: str) -> None:
        """Remember the DSN (the SQLAlchemy driver suffix is stripped)."""
        self._dsn = sqlalchemy_url.replace("+asyncpg", "", 1)

    def _run(self, action: Callable[[asyncpg.Connection], Awaitable[_T]]) -> _T:
        """Run one action on a fresh connection, then close it."""

        async def runner() -> _T:
            connection = await asyncpg.connect(self._dsn)
            try:
                return await action(connection)
            finally:
                await connection.close()

        return asyncio.run(runner())

    def execute(self, sql: str, *args: Any) -> None:
        """Execute a statement."""
        self._run(lambda connection: connection.execute(sql, *args))

    def fetch(self, sql: str, *args: Any) -> list[asyncpg.Record]:
        """Fetch every row."""
        return self._run(lambda connection: connection.fetch(sql, *args))

    def value(self, sql: str, *args: Any) -> Any:
        """Fetch the first column of the first row."""
        return self._run(lambda connection: connection.fetchval(sql, *args))

    def count(self, table: str, where: str = "TRUE", *args: Any) -> int:
        """Count rows of a table matching a WHERE clause."""
        return int(self.value(f'SELECT count(*) FROM "{table}" WHERE {where}', *args))

    def purge_users(self, user_ids: list[int]) -> None:
        """Delete every row owned by the given users, then the users."""
        for table in _OWNED_TABLES_CHILD_FIRST:
            self.execute(f'DELETE FROM "{table}" WHERE "USER_ID" = ANY($1)', user_ids)
        self.execute('DELETE FROM "USR_USER" WHERE id = ANY($1)', user_ids)


@dataclass(frozen=True)
class UserRows:
    """Ids of the rows seeded for one user."""

    user_id: int
    employer_id: int
    employer_name: str
    contract_id: int
    period_id: int
    pension_plan_id: int
    health_plan_id: int
    template_id: str
    template_row_id: int


def seed_user(db: IncomeDb, label: str) -> UserRows:
    """Create a user plus one employer, contract, period, plans and template."""
    tag = f"{label}-{uuid4().hex[:10]}"
    user_id = db.value(
        'INSERT INTO "USR_USER" (identity_uid, email, status) '
        "VALUES ($1, $2, 'ACTIVE') RETURNING id",
        f"uid-{tag}",
        f"{tag}@example.com",
    )
    employer_name = f"Employer {tag}"
    employer_id = db.value(
        'INSERT INTO "INC_EMPLOYER" ("USER_ID", name, country_code) '
        "VALUES ($1, $2, 'CL') RETURNING id",
        user_id,
        employer_name,
    )
    contract_id = db.value(
        'INSERT INTO "INC_EMP_CONT" ("USER_ID", employer_id, started_at, '
        "is_indefinite, position) VALUES ($1, $2, '2025-01-01', TRUE, 'Engineer') "
        "RETURNING id",
        user_id,
        employer_id,
    )
    pension_plan_id = db.value(
        'INSERT INTO "INC_PENS_PLAN" ("USER_ID", institution_id, valid_from, '
        'additional_rate) VALUES ($1, (SELECT min(id) FROM "INC_PENS_INST"), '
        "'2020-01-01', 0.0100) RETURNING id",
        user_id,
    )
    health_plan_id = db.value(
        'INSERT INTO "INC_HLTH_PLAN" ("USER_ID", institution_id, valid_from, '
        'contracted_uf) VALUES ($1, (SELECT min(id) FROM "INC_HLTH_INST" '
        "WHERE is_active), '2020-01-01', 0) RETURNING id",
        user_id,
    )
    period_id = db.value(
        'INSERT INTO "INC_PAYROLL" ("USER_ID", employer_id, accrual_year, '
        "accrual_month, payment_date, worked_days, pension_plan_id) "
        "VALUES ($1, $2, 2026, 1, '2026-01-31', 30, $3) RETURNING id",
        user_id,
        employer_id,
        pension_plan_id,
    )
    db.execute(
        'INSERT INTO "INC_PAY_ITEM" ("USER_ID", payroll_id, concept_id, amount_clp) '
        'VALUES ($1, $2, (SELECT id FROM "INC_PAY_CONCEPT" WHERE code = '
        "'SALARY_BASE'), 1000000)",
        user_id,
        period_id,
    )
    db.execute(
        'INSERT INTO "INC_PAY_PRD_HLTH" ("USER_ID", payroll_id, health_plan_id) '
        "VALUES ($1, $2, $3)",
        user_id,
        period_id,
        health_plan_id,
    )
    template_id = f"tpl-{tag}"
    template_row_id = db.value(
        'INSERT INTO "INC_PAY_PDF_TEMPLATE" ("USER_ID", template_id, employer_id, '
        "employer_match_pattern) VALUES ($1, $2, $3, 'ACME') RETURNING id",
        user_id,
        template_id,
        employer_id,
    )
    db.execute(
        'INSERT INTO "INC_PAY_PDF_TEMPLATE_FIELD" (template_id, pdf_label_pattern, '
        "concept_id) VALUES ($1, 'Sueldo', (SELECT id FROM \"INC_PAY_CONCEPT\" "
        "WHERE code = 'SALARY_BASE'))",
        template_row_id,
    )
    return UserRows(
        user_id=user_id,
        employer_id=employer_id,
        employer_name=employer_name,
        contract_id=contract_id,
        period_id=period_id,
        pension_plan_id=pension_plan_id,
        health_plan_id=health_plan_id,
        template_id=template_id,
        template_row_id=template_row_id,
    )


def seed_complementary_plan(db: IncomeDb, user_id: int) -> int:
    """Create a fixed-CLP complementary insurance plan owned by ``user_id``."""
    provider_id = db.value(
        'INSERT INTO "INC_COMP_PROV" (name) VALUES ($1) RETURNING id',
        f"Provider {uuid4().hex[:10]}",
    )
    return db.value(
        'INSERT INTO "INC_COMP_PLAN" ("USER_ID", provider_id, name, cost_type, '
        "cost_value, valid_from) VALUES ($1, $2, 'Plan', 'fixed_clp', 1000, "
        "'2020-01-01') RETURNING id",
        user_id,
        provider_id,
    )
