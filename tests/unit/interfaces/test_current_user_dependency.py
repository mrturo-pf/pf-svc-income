"""Strict X-PF-User-ID dependency: one seam feeding every owned repository."""

import pytest
from fastapi import Request
from fastapi.testclient import TestClient

from payroll.interfaces.api.dependencies import get_current_user_id
from payroll.interfaces.api.main import app
from payroll.interfaces.api.user_context import UserContextRequiredError

_REQUEST_ID = "3f2b8c1e-5d4a-4b6f-9a7e-1c2d3e4f5a6b"
_MAX_BIGINT = 2**63 - 1
_REJECTED = [
    pytest.param(b"0", id="zero"),
    pytest.param(b"-1", id="negative"),
    pytest.param(b"abc", id="letters"),
    pytest.param("²".encode("latin-1"), id="superscript-two"),
    pytest.param("٣".encode(), id="arabic-indic-digit"),
    pytest.param(b"01", id="leading-zero"),
    pytest.param(b" 1", id="leading-space"),
    pytest.param(b"1 ", id="trailing-space"),
    pytest.param(b"1\n", id="trailing-newline"),
    pytest.param(b"", id="empty"),
    pytest.param(b"1" * 20, id="twenty-digits"),
    pytest.param(str(_MAX_BIGINT + 1).encode(), id="beyond-bigint"),
]


def _request(*values: bytes) -> Request:
    """Build a request carrying one X-PF-User-ID header per value."""
    return Request(
        {
            "type": "http",
            "method": "GET",
            "path": "/payroll/employers",
            "headers": [(b"x-pf-user-id", value) for value in values],
            "query_string": b"",
        }
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [(b"1", 1), (b"42", 42), (str(_MAX_BIGINT).encode(), _MAX_BIGINT)],
)
def test_accepts_one_canonical_positive_integer(value: bytes, expected: int) -> None:
    """A single canonical positive bigint is returned as an int."""
    assert get_current_user_id(_request(value)) == expected


@pytest.mark.parametrize("value", _REJECTED)
def test_rejects_malformed_values(value: bytes) -> None:
    """Anything but a canonical positive bigint is a missing user context."""
    with pytest.raises(UserContextRequiredError):
        get_current_user_id(_request(value))


def test_rejects_missing_and_duplicated_headers() -> None:
    """Zero or several header values never resolve to a user."""
    for request in (_request(), _request(b"1", b"2"), _request(b"1", b"1")):
        with pytest.raises(UserContextRequiredError):
            get_current_user_id(request)


@pytest.mark.parametrize("value", _REJECTED)
def test_http_rejection_has_stable_401_body_and_echoes_request_id(
    value: bytes,
) -> None:
    """Owned endpoints answer 401 through the app's handlers, with X-Request-ID."""
    response = TestClient(app).get(
        "/payroll/employers",
        headers=[("X-PF-User-ID", value), ("X-Request-ID", _REQUEST_ID)],
    )

    assert response.status_code == 401
    assert response.json() == {
        "detail": "User context required.",
        "code": "USER_CONTEXT_REQUIRED",
    }
    assert response.headers["X-Request-ID"] == _REQUEST_ID


@pytest.mark.parametrize(
    "headers",
    [
        [],
        [("X-PF-User-ID", b"1"), ("X-PF-User-ID", b"2")],
    ],
    ids=["missing", "duplicated"],
)
@pytest.mark.parametrize(
    "path",
    ["/payroll/employers", "/reference-data/pension-plans", "/payroll/templates"],
)
def test_missing_or_duplicated_header_is_401_on_owned_endpoints(
    headers: list[tuple[str, bytes]], path: str
) -> None:
    """Reads on owned tables require a user; a request id is generated."""
    response = TestClient(app).get(path, headers=headers)

    assert response.status_code == 401
    assert response.json()["code"] == "USER_CONTEXT_REQUIRED"
    assert response.headers["X-Request-ID"]
