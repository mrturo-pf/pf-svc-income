"""Strict user-id parser and the single get_current_user_id seam."""

import pytest
from fastapi import Request

from payroll.interfaces.api.dependencies import get_current_user_id
from payroll.interfaces.api.user_context import (
    UserContextRequiredError,
    parse_user_id_header,
)

_MAX_BIGINT = 2**63 - 1
_REJECTED = [
    pytest.param("0", id="zero"),
    pytest.param("-1", id="negative"),
    pytest.param("abc", id="letters"),
    pytest.param("²", id="superscript-two"),
    pytest.param("٣", id="arabic-indic-digit"),
    pytest.param("01", id="leading-zero"),
    pytest.param(" 1", id="leading-space"),
    pytest.param("1 ", id="trailing-space"),
    pytest.param("1\n", id="trailing-newline"),
    pytest.param("", id="empty"),
    pytest.param("1" * 20, id="twenty-digits"),
    pytest.param(str(_MAX_BIGINT + 1), id="beyond-bigint"),
]


def _request(state: dict[str, object]) -> Request:
    """Build a request whose scope state is already populated."""
    return Request({"type": "http", "headers": [], "state": state})


@pytest.mark.parametrize(
    ("value", "expected"),
    [("1", 1), ("42", 42), (str(_MAX_BIGINT), _MAX_BIGINT)],
)
def test_parser_accepts_one_canonical_positive_integer(
    value: str, expected: int
) -> None:
    """A single canonical positive bigint is returned as an int."""
    assert parse_user_id_header([value]) == expected


@pytest.mark.parametrize("value", _REJECTED)
def test_parser_rejects_malformed_values(value: str) -> None:
    """Anything but a canonical positive bigint is a missing user context."""
    with pytest.raises(UserContextRequiredError):
        parse_user_id_header([value])


@pytest.mark.parametrize("values", [[], ["1", "2"], ["1", "1"]])
def test_parser_rejects_missing_and_duplicated_values(values: list[str]) -> None:
    """Zero or several header values never resolve to a user."""
    with pytest.raises(UserContextRequiredError):
        parse_user_id_header(values)


def test_dependency_returns_the_middleware_user_id() -> None:
    """The dependency only reads what the middleware validated."""
    assert get_current_user_id(_request({"user_id": 7})) == 7


@pytest.mark.parametrize("state", [{}, {"user_id": None}, {"user_id": "7"}])
def test_dependency_without_valid_state_is_a_programming_error(
    state: dict[str, object],
) -> None:
    """A missing or non-int state value never falls back silently."""
    with pytest.raises(RuntimeError, match="user context middleware"):
        get_current_user_id(_request(state))
