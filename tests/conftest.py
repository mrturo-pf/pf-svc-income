"""Shared pytest fixtures."""

import os
from collections.abc import Iterator
from datetime import date
from decimal import Decimal

import pytest
from helpers.income_database import IntegrationDatabaseUnavailable, start_database

from payroll.application.dto import PayrollPeriodDetailDTO, PayrollSummaryDTO


@pytest.fixture(autouse=True)
def mock_google_identity_token(monkeypatch: pytest.MonkeyPatch) -> None:
    """Use a deterministic identity token in tests instead of ADC."""
    monkeypatch.setattr(
        "google.oauth2.id_token.fetch_id_token",
        lambda _request, audience: f"token-for:{audience}",
    )


@pytest.fixture
def payroll_summary_dto() -> PayrollSummaryDTO:
    """Create a standard PayrollSummaryDTO for testing."""
    return PayrollSummaryDTO(
        period_id=1,
        employer_id=1,
        employer_name="Test Corp",
        period_year=2025,
        period_month=5,
        payment_date=date(2025, 5, 30),
        taxable_income_clp=Decimal("1000000"),
        gross_income_clp=Decimal("1250000"),
        total_discounts_clp=Decimal("250000"),
        net_pay_clp=Decimal("1000000"),
    )


@pytest.fixture
def payroll_period_detail_dto(
    payroll_summary_dto: PayrollSummaryDTO,
) -> PayrollPeriodDetailDTO:
    """Create a standard PayrollPeriodDetailDTO for testing."""
    return PayrollPeriodDetailDTO(
        id=1,
        employer_id=1,
        employer_name="Test Corp",
        employer_tax_id="123456789",
        employer_country_code="CL",
        period_year=2025,
        period_month=5,
        payment_date=date(2025, 5, 30),
        worked_days=30,
        summary=payroll_summary_dto,
        items=[],
        pension_plan_id=1,
        health_plan_id=2,
    )


@pytest.fixture(scope="session")
def income_database_url() -> Iterator[str]:
    """Provide a real PostgreSQL (asyncpg URL) loaded with the pf-db schema.

    Lazy, so unit-only runs never start a container. Where Docker is not
    available the dependent tests are skipped locally, but fail in CI (``CI``
    set) so the ownership checks can never silently stop running there.
    """
    try:
        url, stop = start_database()
    except IntegrationDatabaseUnavailable as error:
        if os.getenv("CI"):
            pytest.fail(str(error))
        pytest.skip(str(error))
    try:
        yield url
    finally:
        stop()
