"""Tests for staged trusted user-context enforcement."""

import pytest
from fastapi import Request, Response

from payroll.interfaces.api.user_context import current_user_id, enforce_user_context


def _request(path: str, headers: dict[str, str] | None = None) -> Request:
    """Build a minimal Starlette request."""
    raw_headers = [
        (key.lower().encode(), value.encode()) for key, value in (headers or {}).items()
    ]
    return Request(
        {
            "type": "http",
            "method": "GET",
            "path": path,
            "headers": raw_headers,
            "query_string": b"",
            "scheme": "http",
            "server": ("testserver", 80),
            "client": ("testclient", 1234),
        }
    )


async def _next(_request: Request) -> Response:
    """Return a successful downstream response."""
    return Response(status_code=204)


def test_current_user_id_rejects_missing_and_malformed_context() -> None:
    """Malformed context never becomes a trusted numeric user ID."""
    assert current_user_id(None) is None
    assert (
        current_user_id(type("Request", (), {"headers": {"X-PF-User-ID": "bad"}})())
        is None
    )
    assert (
        current_user_id(type("Request", (), {"headers": {"X-PF-User-ID": "42"}})())
        == 42
    )


@pytest.mark.asyncio
async def test_legacy_mode_preserves_requests(monkeypatch) -> None:
    """Legacy mode does not require the new proxy context."""
    monkeypatch.setenv("AUTH_MODE", "LEGACY_ONLY")

    response = await enforce_user_context(_request("/payroll/1"), _next)

    assert response.status_code == 204


@pytest.mark.asyncio
async def test_user_only_requires_active_context(monkeypatch) -> None:
    """User-only mode rejects missing and disabled contexts."""
    monkeypatch.setenv("AUTH_MODE", "USER_ONLY")

    missing = await enforce_user_context(_request("/payroll/1"), _next)
    disabled = await enforce_user_context(
        _request(
            "/payroll/1",
            {"X-PF-User-ID": "42", "X-PF-User-Status": "DISABLED"},
        ),
        _next,
    )
    active = await enforce_user_context(
        _request(
            "/payroll/1",
            {"X-PF-User-ID": "42", "X-PF-User-Status": "ACTIVE"},
        ),
        _next,
    )

    assert missing.status_code == 401
    assert disabled.status_code == 403
    assert active.status_code == 204
