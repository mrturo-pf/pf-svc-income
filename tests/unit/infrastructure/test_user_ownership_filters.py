"""Unit checks for repository ownership predicates."""

from datetime import date

import pytest
from sqlalchemy import select
from sqlalchemy.dialects import postgresql

from payroll.infrastructure.db.models.payroll import PayrollPeriodModel
from payroll.infrastructure.db.models.pdf_template import PdfTemplateModel
from payroll.infrastructure.db.models.reference_data import PayrollConceptModel
from payroll.infrastructure.db.repositories.payroll_repository_queries import (
    SqlAlchemyPayrollQueryRepository,
)
from payroll.infrastructure.db.repositories.payroll_repository_shared import (
    SqlAlchemyPayrollRepositoryBase,
)
from payroll.infrastructure.db.repositories.reference_data_repository import (
    SqlAlchemyReferenceDataRepository,
)
from payroll.infrastructure.db.repositories.template_repository import (
    SqlAlchemyTemplateRepository,
)


def _sql(statement) -> str:
    """Compile a statement using PostgreSQL syntax for stable assertions."""
    return str(statement.compile(dialect=postgresql.dialect()))


def test_payroll_repository_filters_periods_for_current_user() -> None:
    """Payroll ownership predicate contains the trusted current user ID."""
    repository = object.__new__(SqlAlchemyPayrollRepositoryBase)
    repository._current_user_id = 42

    statement = repository._owned(select(PayrollPeriodModel), PayrollPeriodModel)

    compiled = _sql(statement)
    assert '"INC_PAYROLL"."USER_ID"' in compiled
    assert '"INC_PAYROLL"."USER_ID" =' in compiled


@pytest.mark.asyncio
async def test_current_period_query_filters_for_current_user() -> None:
    """The payroll window anchor cannot select another user's period."""

    class Result:
        def first(self):
            return None

    class Session:
        statement = None

        async def execute(self, statement):
            self.statement = statement
            return Result()

    repository = object.__new__(SqlAlchemyPayrollQueryRepository)
    repository._current_user_id = 42
    session = Session()
    repository._session = session

    await repository._resolve_current_period_row(date(2026, 12, 5))

    compiled = _sql(session.statement)
    assert '"INC_PAYROLL"."USER_ID"' in compiled
    assert '"INC_PAYROLL"."USER_ID" =' in compiled


def test_template_repository_filters_for_current_user() -> None:
    """Template ownership predicate contains the trusted current user ID."""
    repository = object.__new__(SqlAlchemyTemplateRepository)
    repository._current_user_id = 42

    statement = repository._owned(select(PdfTemplateModel))

    compiled = _sql(statement)
    assert '"INC_PAY_PDF_TEMPLATE"."USER_ID" =' in compiled


def test_payroll_concept_catalog_remains_global() -> None:
    """Global payroll concepts never receive a user ownership predicate."""
    repository = object.__new__(SqlAlchemyReferenceDataRepository)
    repository._current_user_id = 42

    statement = repository._owned(select(PayrollConceptModel), PayrollConceptModel)

    assert "USER_ID" not in _sql(statement)


def test_legacy_repository_does_not_add_ownership_predicate() -> None:
    """Legacy compatibility leaves statements unchanged without a user context."""
    repository = object.__new__(SqlAlchemyPayrollRepositoryBase)
    repository._current_user_id = None

    statement = repository._owned(select(PayrollPeriodModel), PayrollPeriodModel)

    assert "\nWHERE " not in _sql(statement)


def test_legacy_reference_repository_does_not_add_ownership_predicate() -> None:
    """Reference catalog compatibility leaves statements unchanged."""
    repository = object.__new__(SqlAlchemyReferenceDataRepository)
    repository._current_user_id = None

    statement = repository._owned(select(PayrollConceptModel), PayrollConceptModel)

    assert "\nWHERE " not in _sql(statement)
