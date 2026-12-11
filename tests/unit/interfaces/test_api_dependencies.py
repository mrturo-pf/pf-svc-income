"""Tests for API dependency injection."""

from unittest.mock import MagicMock

import pytest

from helpers.db_fakes import assert_get_transactional_session_lifecycle
from payroll.application.use_cases.deflate_amounts import DeflateAmounts
from payroll.application.use_cases.delete_payroll_periods import DeletePayrollPeriods
from payroll.application.use_cases.import_payroll import ImportPayroll
from payroll.application.use_cases.preview_pdf_import import PreviewPdfImport
from payroll.application.use_cases.process_imported_payroll_periods import (
    ProcessImportedPayrollPeriods,
)
from payroll.interfaces.api import dependencies
from payroll.interfaces.api.dependencies import (
    get_complementary_insurance_repository,
    get_transactional_complementary_insurance_repository,
    get_deflate_amounts_use_case,
    get_transactional_delete_payroll_periods_use_case,
    get_transactional_import_payroll_use_case,
    get_transactional_payroll_repository,
    get_preview_pdf_import_use_case,
    get_process_imported_payroll_periods_use_case,
    get_template_reader,
    get_template_repository,
    get_transactional_process_imported_payroll_periods_use_case,
)


def test_get_transactional_delete_payroll_periods_use_case_is_instantiable() -> None:
    """Test that the delete-periods use case can be created."""
    use_case = get_transactional_delete_payroll_periods_use_case(repository=MagicMock())
    assert isinstance(use_case, DeletePayrollPeriods)


def test_every_owned_repository_factory_depends_on_the_user_dependency() -> None:
    """No repository factory can be resolved without the strict user dependency."""
    from fastapi.dependencies.utils import get_dependant

    factories = [
        dependencies.get_reference_data_repository,
        dependencies.get_payroll_repository,
        dependencies.get_complementary_insurance_repository,
        dependencies.get_template_repository,
        dependencies.get_template_reader,
        dependencies.get_transactional_payroll_repository,
        dependencies.get_transactional_complementary_insurance_repository,
    ]
    for factory in factories:
        calls = {sub.call for sub in get_dependant(path="/", call=factory).dependencies}
        assert dependencies.get_current_user_id in calls, factory.__name__


def test_get_complementary_insurance_repository() -> None:
    """Test getting complementary insurance repository."""
    session = MagicMock()
    repository = get_complementary_insurance_repository(user_id=7, session=session)
    assert repository._current_user_id == 7


def test_get_template_repository() -> None:
    """Test getting the full CRUD template repository."""
    session = MagicMock()
    repository = get_template_repository(user_id=7, session=session)
    assert repository._current_user_id == 7


def test_get_template_reader() -> None:
    """Test getting the read-only template reader.

    Same concrete class as get_template_repository() -- see that
    function's own docstring -- but resolved through its own dependency
    provider, so this covers that provider function's body too.
    """
    session = MagicMock()
    reader = get_template_reader(user_id=7, session=session)
    assert reader._current_user_id == 7


def test_get_process_imported_payroll_periods_use_case_is_instantiable() -> None:
    """Test that the process-imported-payroll use case can be created."""
    repository = MagicMock()
    ci_repository = MagicMock()
    use_case = get_process_imported_payroll_periods_use_case(
        repository=repository,
        complementary_insurance_repository=ci_repository,
    )
    assert isinstance(use_case, ProcessImportedPayrollPeriods)


def test_get_deflate_amounts_use_case_is_instantiable() -> None:
    """Test that the deflate amounts use case can be created."""
    repository = MagicMock()
    use_case = get_deflate_amounts_use_case(repository=repository)
    assert isinstance(use_case, DeflateAmounts)


def test_get_preview_pdf_import_use_case_is_instantiable() -> None:
    """Test that the preview pdf import use case can be created."""
    reference_data = MagicMock()
    template_reader = MagicMock()
    use_case = get_preview_pdf_import_use_case(
        reference_data=reference_data, template_reader=template_reader
    )
    assert isinstance(use_case, PreviewPdfImport)


@pytest.mark.asyncio
async def test_get_transactional_session_manages_lifecycle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """get_transactional_session() delegates its lifecycle correctly."""
    await assert_get_transactional_session_lifecycle(monkeypatch, dependencies)


def test_get_transactional_payroll_repository() -> None:
    """Test building a payroll repository bound to a transactional scope."""
    scope = MagicMock(session=MagicMock())
    repository = get_transactional_payroll_repository(user_id=7, scope=scope)
    assert repository._current_user_id == 7


def test_get_transactional_complementary_insurance_repository() -> None:
    """Test building a complementary insurance repository from the scope."""
    scope = MagicMock(session=MagicMock())
    repository = get_transactional_complementary_insurance_repository(
        user_id=7, scope=scope
    )
    assert repository._current_user_id == 7


def test_get_transactional_import_payroll_use_case_is_instantiable() -> None:
    """Test that the rows-import use case can be created."""
    repository = MagicMock()
    use_case = get_transactional_import_payroll_use_case(repository)
    assert isinstance(use_case, ImportPayroll)


def test_get_transactional_process_imported_payroll_periods_use_case() -> None:
    """Test that the rows-import post-processing use case can be created."""
    repository = MagicMock()
    ci_repository = MagicMock()
    use_case = get_transactional_process_imported_payroll_periods_use_case(
        repository=repository,
        complementary_insurance_repository=ci_repository,
    )
    assert isinstance(use_case, ProcessImportedPayrollPeriods)
