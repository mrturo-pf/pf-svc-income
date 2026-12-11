"""Integration tests for the local authentication boundary."""

from fastapi.testclient import TestClient

from payroll.interfaces.api.main import app

_USER_CONTEXT_REQUIRED = {
    "detail": "User context required.",
    "code": "USER_CONTEXT_REQUIRED",
}


def test_business_route_without_user_context_is_401_not_403() -> None:
    """Owned routes demand the trusted user header; no API key is involved."""
    response = TestClient(app).get("/payroll/employers")

    assert response.status_code == 401
    assert response.json() == _USER_CONTEXT_REQUIRED


def test_business_route_ignores_legacy_client_api_key() -> None:
    """A legacy API key neither authenticates nor changes the rejection."""
    client = TestClient(app, headers={"X-API-Key": "legacy-value"})

    response = client.get("/reference-data/pension-institutions")

    assert response.status_code == 401
    assert response.json() == _USER_CONTEXT_REQUIRED


def test_health_returns_200_without_any_key() -> None:
    """/health is public: neither an API key nor a user context is required."""
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
