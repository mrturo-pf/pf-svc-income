"""Every insert into an owned table persists USER_ID of the caller (real PostgreSQL)."""

import asyncio
from datetime import date

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from helpers.http_client import trusted_client
from helpers.ownership_db import (
    OWNED_TABLES,
    IncomeDb,
    UserRows,
    seed_complementary_plan,
)
from payroll.infrastructure.db.repositories.complementary_insurance_repository import (
    SqlAlchemyComplementaryInsuranceRepository,
)

_CSV_HEADER = "period_month,period_year,employer,payment_date,worked_days,"
_CSV_COLUMNS = "employment_contract_kind,salary_base,net_pay\n"


def _period_id(db: IncomeDb, employer_id: int, month: int) -> int:
    """Return the id of the 2026 period of an employer."""
    return db.value(
        'SELECT id FROM "INC_PAYROLL" WHERE employer_id = $1 '
        "AND accrual_year = 2026 AND accrual_month = $2",
        employer_id,
        month,
    )


def _owners(db: IncomeDb, table: str, where: str, *args: object) -> set[int]:
    """Return the distinct USER_IDs of the matching rows."""
    rows = db.fetch(f'SELECT "USER_ID" FROM "{table}" WHERE {where}', *args)
    return {row[0] for row in rows}


def _json_import_body(employer: str, month: int, mode: str = "commit") -> dict:
    """Build a one-period JSON import whose declared net equals its income."""
    return {
        "mode": mode,
        "periods": [
            {
                "employer": employer,
                "period_year": 2026,
                "period_month": month,
                "payment_date": f"2026-{month:02d}-28",
                "worked_days": 30,
                "declared_net_pay_clp": "1000000",
                "rows": [{"concept_code": "SALARY_BASE", "amount_clp": "1000000"}],
            }
        ],
    }


def test_declared_owned_tables_match_the_schema(db: IncomeDb) -> None:
    """The helper's table list is exactly the schema's USER_ID-carrying tables."""
    rows = db.fetch(
        "SELECT table_name FROM information_schema.columns "
        "WHERE column_name = 'USER_ID' AND table_name LIKE 'INC\\_%'"
    )
    assert {row[0] for row in rows} == OWNED_TABLES


def test_employer_and_contract_creation_persists_the_caller(
    db: IncomeDb, db_app: FastAPI, users: tuple[UserRows, UserRows]
) -> None:
    """POST /payroll/employers and /payroll/contracts own the new rows."""
    user_a, _ = users
    client = trusted_client(db_app, user_a.user_id)

    employer = client.post(
        "/payroll/employers",
        json={"employers": [{"name": f"New {user_a.user_id}", "country_code": "CL"}]},
    )
    employer_id = employer.json()[0]["id"]
    contract = client.post(
        "/payroll/contracts",
        json={
            "contracts": [
                {
                    "employer_id": employer_id,
                    "started_at": "2024-01-01",
                    "is_indefinite": True,
                }
            ]
        },
    )

    assert (employer.status_code, contract.status_code) == (200, 200)
    assert _owners(db, "INC_EMPLOYER", "id = $1", employer_id) == {user_a.user_id}
    contract_id = contract.json()[0]["id"]
    assert _owners(db, "INC_EMP_CONT", "id = $1", contract_id) == {user_a.user_id}


def test_json_import_persists_the_caller_on_every_owned_table(
    db: IncomeDb, db_app: FastAPI, users: tuple[UserRows, UserRows]
) -> None:
    """POST /payroll/import/json owns period, items, snapshots, and insurance."""
    user_a, user_b = users
    plan_a = seed_complementary_plan(db, user_a.user_id)
    seed_complementary_plan(db, user_b.user_id)

    response = trusted_client(db_app, user_a.user_id).post(
        "/payroll/import/json", json=_json_import_body(user_a.employer_name, 2)
    )

    assert response.status_code == 200, response.text
    period_id = _period_id(db, user_a.employer_id, 2)
    assert _owners(db, "INC_PAYROLL", "id = $1", period_id) == {user_a.user_id}
    assert _owners(db, "INC_PAY_ITEM", "payroll_id = $1", period_id) == {user_a.user_id}
    health = _owners(db, "INC_PAY_PRD_HLTH", "payroll_id = $1", period_id)
    assert health == {user_a.user_id}
    snapshot = db.fetch(
        'SELECT health_plan_id FROM "INC_PAY_PRD_HLTH" WHERE payroll_id = $1',
        period_id,
    )
    assert [row[0] for row in snapshot] == [user_a.health_plan_id]
    insurance = db.fetch(
        'SELECT "USER_ID", complementary_insurance_plan_id FROM "INC_PAY_PRD_COMP" '
        "WHERE payroll_id = $1",
        period_id,
    )
    assert [tuple(row) for row in insurance] == [(user_a.user_id, plan_a)]


def test_spreadsheet_import_persists_the_caller(
    db: IncomeDb, db_app: FastAPI, users: tuple[UserRows, UserRows]
) -> None:
    """POST /payroll/import/spreadsheet owns the imported period and items."""
    user_a, _ = users
    csv = (
        f"{_CSV_HEADER}{_CSV_COLUMNS}"
        f"3,2026,{user_a.employer_name},2026-03-31,30,indefinite,1000000,1000000\n"
    )

    response = trusted_client(db_app, user_a.user_id).post(
        "/payroll/import/spreadsheet",
        files={"file": ("payroll.csv", csv.encode(), "text/csv")},
    )

    assert response.status_code == 200, response.text
    period_id = _period_id(db, user_a.employer_id, 3)
    assert _owners(db, "INC_PAYROLL", "id = $1", period_id) == {user_a.user_id}
    assert _owners(db, "INC_PAY_ITEM", "payroll_id = $1", period_id) == {user_a.user_id}
    assert _owners(db, "INC_PAY_PRD_HLTH", "payroll_id = $1", period_id) == {
        user_a.user_id
    }


def test_import_for_a_foreign_employer_name_is_rejected(
    db: IncomeDb, db_app: FastAPI, users: tuple[UserRows, UserRows]
) -> None:
    """B's employer name is unknown to A: nothing is written for B."""
    user_a, user_b = users
    before = db.count("INC_PAYROLL", '"USER_ID" = $1', user_b.user_id)

    response = trusted_client(db_app, user_a.user_id).post(
        "/payroll/import/json", json=_json_import_body(user_b.employer_name, 4)
    )

    assert response.status_code == 409, response.text
    assert db.count("INC_PAYROLL", '"USER_ID" = $1', user_b.user_id) == before


async def _exercise_complementary_repository(
    url: str, user_id: int, period_id: int, own_plan: int, foreign_plan: int
) -> tuple[list[int], bool, bool, list[int]]:
    """Drive the repository as ``user_id`` and report what it could see."""
    engine = create_async_engine(url, poolclass=NullPool)
    try:
        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            repository = SqlAlchemyComplementaryInsuranceRepository(session, user_id)
            listed = await repository.get_vigent_plans(date(2026, 1, 31))
            found_own = await repository.get_plan_by_id(own_plan)
            found_foreign = await repository.get_plan_by_id(foreign_plan)
            await repository.assign_plans_to_period(period_id, [own_plan])
            await session.commit()
            assigned = await repository.get_period_plans(period_id)
    finally:
        await engine.dispose()
    return (
        [plan.id for plan in listed],
        found_own is not None,
        found_foreign is not None,
        [plan.id for plan in assigned],
    )


def test_complementary_repository_assigns_only_the_callers_plans(
    db: IncomeDb, income_database_url: str, users: tuple[UserRows, UserRows]
) -> None:
    """Plans of another user are neither listed, found, nor assignable."""
    user_a, user_b = users
    plan_a = seed_complementary_plan(db, user_a.user_id)
    plan_b = seed_complementary_plan(db, user_b.user_id)

    listed, found_own, found_foreign, assigned = asyncio.run(
        _exercise_complementary_repository(
            income_database_url, user_a.user_id, user_a.period_id, plan_a, plan_b
        )
    )

    assert listed == [plan_a]
    assert (found_own, found_foreign) == (True, False)
    assert assigned == [plan_a]
    assert _owners(db, "INC_PAY_PRD_COMP", "payroll_id = $1", user_a.period_id) == {
        user_a.user_id
    }
