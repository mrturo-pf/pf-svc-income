"""Repositories refuse to exist without an authenticated user."""

import pytest

from payroll.interfaces import repositories

_SESSION = object()


@pytest.mark.parametrize(
    "build",
    [
        lambda user: repositories.SqlAlchemyPayrollRepository(
            _SESSION, current_user_id=user
        ),
        lambda user: repositories.SqlAlchemyReferenceDataRepository(_SESSION, user),
        lambda user: repositories.SqlAlchemyTemplateRepository(_SESSION, user),
        lambda user: repositories.SqlAlchemyComplementaryInsuranceRepository(
            _SESSION, user
        ),
    ],
    ids=["payroll", "reference-data", "templates", "complementary-insurance"],
)
def test_repository_requires_a_user_id(build) -> None:
    """None (or a non-positive/boolean id) is a programming error, not a fallback."""
    for invalid in (None, 0, -3, True, "7"):
        with pytest.raises(ValueError, match="current_user_id"):
            build(invalid)
    assert build(7) is not None


def test_user_id_is_mandatory_in_the_constructor_signature() -> None:
    """Omitting the user id altogether is a TypeError."""
    with pytest.raises(TypeError):
        repositories.SqlAlchemyPayrollRepository(_SESSION)  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        repositories.SqlAlchemyComplementaryInsuranceRepository(_SESSION)  # type: ignore[call-arg]
