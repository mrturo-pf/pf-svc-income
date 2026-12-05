"""Real PostgreSQL cross-user ownership integration checks."""

import os
import asyncpg
import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from payroll.application.errors import PayrollPeriodNotFoundError
from payroll.infrastructure.db.repositories.payroll_repository import (
    SqlAlchemyPayrollRepository,
)
from payroll.infrastructure.db.repositories.reference_data_repository import (
    SqlAlchemyReferenceDataRepository,
)
from payroll.infrastructure.db.repositories.template_repository import (
    SqlAlchemyTemplateRepository,
)


pytestmark = pytest.mark.skipif(
    not os.getenv("PF_SVC_INCOME_DATABASE_URL"),
    reason="PF_SVC_INCOME_DATABASE_URL is required for ownership integration tests",
)


def _asyncpg_url(url: str) -> str:
    """Convert SQLAlchemy's asyncpg URL to an asyncpg DSN."""
    return url.replace("postgresql+asyncpg://", "postgresql://", 1)


@pytest.mark.asyncio
async def test_user_a_cannot_read_user_b_income_entities() -> None:
    """Repositories prevent user A from reading user B's owned rows."""
    database_url = os.environ["PF_SVC_INCOME_DATABASE_URL"]
    raw = await asyncpg.connect(_asyncpg_url(database_url))
    suffix = "ownership_ab"
    try:
        user_a = await raw.fetchval(
            'INSERT INTO "USR_USER" (identity_uid, email, status) '
            "VALUES ('ownership-a', 'ownership-a@example.com', 'ACTIVE') RETURNING id"
        )
        user_b = await raw.fetchval(
            'INSERT INTO "USR_USER" (identity_uid, email, status) '
            "VALUES ('ownership-b', 'ownership-b@example.com', 'ACTIVE') RETURNING id"
        )
        institution_id = await raw.fetchval(
            'INSERT INTO "INC_PENS_INST" '
            "(code, name, mandatory_rate, is_active) "
            "VALUES ($1, $2, 0.1, true) RETURNING id",
            f"OWN-{suffix}",
            "Ownership AFP",
        )
        employer_id = await raw.fetchval(
            'INSERT INTO "INC_EMPLOYER" ("USER_ID", name, country_code) '
            "VALUES ($1, $2, 'CL') RETURNING id",
            user_b,
            f"Owner B {suffix}",
        )
        period_id = await raw.fetchval(
            'INSERT INTO "INC_PAYROLL" '
            '("USER_ID", employer_id, accrual_year, accrual_month, '
            "payment_date, worked_days) "
            "VALUES ($1, $2, 2024, 1, '2024-01-31', 30) RETURNING id",
            user_b,
            employer_id,
        )
        pension_plan_id = await raw.fetchval(
            'INSERT INTO "INC_PENS_PLAN" '
            '("USER_ID", institution_id, valid_from, additional_rate) '
            "VALUES ($1, $2, '2024-01-01', 0.01) RETURNING id",
            user_b,
            institution_id,
        )
        await raw.execute(
            'INSERT INTO "INC_PAY_CONCEPT" '
            "(code, name, kind, is_taxable) "
            "VALUES ($1, 'Shared test concept', 'income', true)",
            f"OWN_B_{suffix}",
        )
        await raw.execute(
            'INSERT INTO "INC_PAY_PDF_TEMPLATE" '
            '("USER_ID", template_id, employer_id, employer_match_pattern, '
            "version, is_active) "
            "VALUES ($1, $2, $3, 'Owner B', 1, true)",
            user_b,
            f"template-{suffix}",
            employer_id,
        )
        await raw.close()

        engine = create_async_engine(database_url)
        factory = async_sessionmaker(engine, expire_on_commit=False)
        try:
            async with factory() as session:
                reference_a = SqlAlchemyReferenceDataRepository(session, user_a)
                reference_b = SqlAlchemyReferenceDataRepository(session, user_b)
                payroll_a = SqlAlchemyPayrollRepository(session, current_user_id=user_a)
                templates_a = SqlAlchemyTemplateRepository(session, user_a)
                templates_b = SqlAlchemyTemplateRepository(session, user_b)

                assert await reference_a.list_pension_plans() == []
                assert len(await reference_b.list_pension_plans()) == 1
                concepts_a = await reference_a.list_payroll_concepts()
                concepts_b = await reference_b.list_payroll_concepts()
                assert any(concept.code == f"OWN_B_{suffix}" for concept in concepts_a)
                assert any(concept.code == f"OWN_B_{suffix}" for concept in concepts_b)
                with pytest.raises(PayrollPeriodNotFoundError):
                    await payroll_a._get_period(period_id)
                assert await templates_a.get_template(f"template-{suffix}") is None
                assert await templates_b.get_template(f"template-{suffix}") is not None
        finally:
            await engine.dispose()
    finally:
        if not raw.is_closed():
            await raw.close()
        cleanup = await asyncpg.connect(_asyncpg_url(database_url))
        try:
            await cleanup.execute(
                'DELETE FROM "INC_PAY_PDF_TEMPLATE" WHERE template_id = $1',
                f"template-{suffix}",
            )
            await cleanup.execute('DELETE FROM "INC_PAYROLL" WHERE id = $1', period_id)
            await cleanup.execute(
                'DELETE FROM "INC_EMPLOYER" WHERE id = $1', employer_id
            )
            await cleanup.execute(
                'DELETE FROM "INC_PENS_PLAN" WHERE id = $1', pension_plan_id
            )
            await cleanup.execute(
                'DELETE FROM "INC_PAY_CONCEPT" WHERE code = $1', f"OWN_B_{suffix}"
            )
            await cleanup.execute(
                'DELETE FROM "INC_PENS_INST" WHERE id = $1', institution_id
            )
            await cleanup.execute(
                'DELETE FROM "USR_USER" WHERE id IN ($1, $2)', user_a, user_b
            )
        finally:
            await cleanup.close()
