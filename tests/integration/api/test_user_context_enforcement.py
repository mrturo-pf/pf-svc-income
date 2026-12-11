"""Fail-closed trusted user-context enforcement on the real application."""

from collections.abc import Iterator

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient

from payroll.interfaces.api.dependencies import (
    get_current_user_id,
    get_payroll_queries,
)
from payroll.interfaces.api.main import app

_REQUEST_ID = "3F2B8C1E-5D4A-4B6F-9A7E-1C2D3E4F5A6B"
_NORMALIZED_REQUEST_ID = _REQUEST_ID.lower()
_REQUIRED = {"detail": "User context required.", "code": "USER_CONTEXT_REQUIRED"}
_DISABLED = {"detail": "User is not active.", "code": "USER_DISABLED"}
_MAX_BIGINT = 2**63 - 1


class _QueriesStub:
    """Queries stub that records the user id it was built for."""

    def __init__(self, user_id: int) -> None:
        self.user_id = user_id

    async def list_period_ranges(self, **_kwargs: object) -> list[object]:
        """Return no periods."""
        return []


class _Calls:
    """Record every construction of the stubbed dependency."""

    def __init__(self) -> None:
        self.user_ids: list[int] = []


@pytest.fixture
def calls() -> Iterator[_Calls]:
    """Override the queries dependency with a recording stub."""
    recorded = _Calls()

    def _stub(user_id: int = Depends(get_current_user_id)) -> _QueriesStub:
        recorded.user_ids.append(user_id)
        return _QueriesStub(user_id)

    app.dependency_overrides[get_payroll_queries] = _stub
    yield recorded
    app.dependency_overrides.pop(get_payroll_queries, None)


def _get(
    headers: list[tuple[str, str]], path: str = "/payroll"
) -> tuple[TestClient, object]:
    client = TestClient(app)
    return client, client.get(path, headers=headers)


def _active(user_id: str = "1") -> list[tuple[str, str]]:
    return [("X-PF-User-ID", user_id), ("X-PF-User-Status", "ACTIVE")]


def test_missing_context_is_401_and_echoes_request_id(calls: _Calls) -> None:
    """No headers: 401, normalized request id echoed, handler never built."""
    _, response = _get([("X-Request-ID", _REQUEST_ID)])

    assert response.status_code == 401
    assert response.json() == _REQUIRED
    assert response.headers["X-Request-ID"] == _NORMALIZED_REQUEST_ID
    assert calls.user_ids == []


@pytest.mark.parametrize(
    "user_id",
    ["0", "-1", "abc", "²", " 1", "1" * 20, str(_MAX_BIGINT + 1), "", "01"],
)
def test_malformed_user_id_is_401(calls: _Calls, user_id: str) -> None:
    """Non-canonical ids never reach the route."""
    headers = [
        ("X-PF-User-ID", user_id.encode("latin-1", "ignore")),
        ("X-PF-User-Status", "ACTIVE"),
    ]
    response = TestClient(app).get("/payroll", headers=headers)

    assert response.status_code == 401
    assert response.json() == _REQUIRED
    assert calls.user_ids == []


def test_duplicate_user_id_is_401(calls: _Calls) -> None:
    """Two X-PF-User-ID values are rejected."""
    _, response = _get(
        [("X-PF-User-ID", "1"), ("X-PF-User-ID", "1"), ("X-PF-User-Status", "ACTIVE")]
    )

    assert response.status_code == 401
    assert calls.user_ids == []


def test_missing_status_is_401(calls: _Calls) -> None:
    """A user id without status is an incomplete context."""
    _, response = _get([("X-PF-User-ID", "1")])

    assert response.status_code == 401
    assert response.json() == _REQUIRED
    assert calls.user_ids == []


def test_duplicate_status_is_401(calls: _Calls) -> None:
    """Two status values are ambiguous and rejected as missing context."""
    _, response = _get(
        [
            ("X-PF-User-ID", "1"),
            ("X-PF-User-Status", "ACTIVE"),
            ("X-PF-User-Status", "ACTIVE"),
        ]
    )

    assert response.status_code == 401
    assert response.json() == _REQUIRED
    assert calls.user_ids == []


@pytest.mark.parametrize("status", ["DISABLED", "active", "PENDING", ""])
def test_non_active_status_is_403(calls: _Calls, status: str) -> None:
    """Only the exact value ACTIVE is accepted."""
    _, response = _get(
        [
            ("X-PF-User-ID", "1"),
            ("X-PF-User-Status", status),
            ("X-Request-ID", _REQUEST_ID),
        ]
    )

    assert response.status_code == 403
    assert response.json() == _DISABLED
    assert response.headers["X-Request-ID"] == _NORMALIZED_REQUEST_ID
    assert calls.user_ids == []


@pytest.mark.parametrize("path", ["/health", "/openapi.json", "/docs", "/redoc"])
def test_public_paths_need_no_context(path: str) -> None:
    """Liveness and documentation stay open."""
    assert TestClient(app).get(path).status_code == 200


def test_oauth2_redirect_path_is_public() -> None:
    """The swagger redirect helper is public as well."""
    response = TestClient(app).get("/docs/oauth2-redirect")

    assert response.status_code == 200


def test_health_with_trailing_slash_is_not_public() -> None:
    """Only the exact /health path is public."""
    response = TestClient(app).get("/health/", follow_redirects=False)

    assert response.status_code == 401


def test_malformed_request_id_is_400_before_authentication() -> None:
    """Correlation wraps authentication, so a bad id wins over a missing context."""
    _, response = _get([("X-Request-ID", "not-a-uuid")])

    assert response.status_code == 400
    assert response.json()["code"] == "request_id_malformed"


def test_auth_mode_legacy_only_environment_is_ignored(
    calls: _Calls, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No runtime switch exists: AUTH_MODE=LEGACY_ONLY still fails closed."""
    monkeypatch.setenv("AUTH_MODE", "LEGACY_ONLY")

    _, response = _get([])

    assert response.status_code == 401
    assert response.json() == _REQUIRED


def test_active_context_reaches_the_route_with_int_user_id(calls: _Calls) -> None:
    """A valid trusted context hands the parsed integer to the dependency."""
    _, response = _get(_active("42"))

    assert response.status_code == 200
    assert response.json() == []
    assert calls.user_ids == [42]
    assert isinstance(calls.user_ids[0], int)


def test_unknown_path_without_context_is_401_not_404() -> None:
    """Unknown paths do not reveal routing without a trusted context."""
    _, response = _get([], path="/does-not-exist")

    assert response.status_code == 401
    assert response.json() == _REQUIRED


def test_unknown_path_with_context_is_404() -> None:
    """With a valid context routing proceeds as usual."""
    _, response = _get(_active(), path="/does-not-exist")

    assert response.status_code == 404


def test_spreadsheet_template_requires_context() -> None:
    """The blank template is protected like every other route."""
    path = "/payroll/spreadsheet/template"

    assert _get([], path=path)[1].status_code == 401
    assert _get(_active(), path=path)[1].status_code == 200


def test_protected_operations_document_401_and_403() -> None:
    """The OpenAPI schema lists 401/403 without advertising trusted headers."""
    schema = TestClient(app).get("/openapi.json").json()

    operation = schema["paths"]["/payroll"]["get"]
    assert {"401", "403"} <= set(operation["responses"])
    names = {parameter["name"] for parameter in operation.get("parameters", [])}
    assert not {name for name in names if name.startswith("X-PF-User")}
    assert "401" not in schema["paths"]["/health"]["get"]["responses"]
