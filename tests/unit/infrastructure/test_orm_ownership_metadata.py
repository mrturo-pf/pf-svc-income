"""ORM metadata mirrors pf-db: owned tables have NOT NULL USER_ID."""

import pytest

import payroll.infrastructure.db.models  # noqa: F401  (registers every table)
from payroll.infrastructure.db.base import Base

OWNED = [
    "INC_EMPLOYER",
    "INC_EMP_CONT",
    "INC_PENS_PLAN",
    "INC_HLTH_PLAN",
    "INC_COMP_PLAN",
    "INC_PAYROLL",
    "INC_PAY_PRD_HLTH",
    "INC_PAY_PRD_COMP",
    "INC_PAY_ITEM",
    "INC_PAY_PDF_TEMPLATE",
]


@pytest.mark.parametrize("table", OWNED)
def test_owned_tables_declare_user_id_not_nullable(table: str) -> None:
    """The ORM refuses to build an owned row without a user."""
    column = Base.metadata.tables[table].c["USER_ID"]
    assert column.nullable is False
    assert column.foreign_keys


def test_global_concept_catalog_has_no_user_id() -> None:
    """INC_PAY_CONCEPT is a global catalog."""
    assert "USER_ID" not in Base.metadata.tables["INC_PAY_CONCEPT"].c


def test_only_the_ten_owned_tables_carry_user_id() -> None:
    """No other table silently gained (or lost) an owner column."""
    carrying = {
        name
        for name, table in Base.metadata.tables.items()
        if "USER_ID" in table.c and name.startswith("INC_")
    }
    assert carrying == set(OWNED)
