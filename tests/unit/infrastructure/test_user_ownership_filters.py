"""Unit checks for repository ownership predicates."""

from sqlalchemy import select
from sqlalchemy.dialects import postgresql

from payroll.infrastructure.db.models.payroll import PayrollPeriodModel
from payroll.infrastructure.db.models.reference_data import PayrollConceptModel
from payroll.infrastructure.db.repositories.payroll_repository_shared import (
    SqlAlchemyPayrollRepositoryBase,
)
from payroll.infrastructure.db.repositories.reference_data_repository import (
    SqlAlchemyReferenceDataRepository,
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
    assert 'WHERE "INC_PAYROLL"."USER_ID" =' in compiled


def test_reference_repository_filters_personal_concepts() -> None:
    """Reference repository ownership predicate scopes concepts to one user."""
    repository = object.__new__(SqlAlchemyReferenceDataRepository)
    repository._current_user_id = 42

    statement = repository._owned(select(PayrollConceptModel), PayrollConceptModel)

    compiled = _sql(statement)
    assert '"INC_PAY_CONCEPT"."USER_ID"' in compiled
    assert 'WHERE "INC_PAY_CONCEPT"."USER_ID" =' in compiled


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
