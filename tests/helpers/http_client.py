"""HTTP test client that mimics the trusted gateway-proxy user context."""

from fastapi import FastAPI
from fastapi.testclient import TestClient


def trusted_client(
    app: FastAPI, user_id: int = 1, *, raise_server_exceptions: bool = True
) -> TestClient:
    """Build a client sending the headers the gateway proxy forwards.

    The service trusts ``X-PF-User-ID`` / ``X-PF-User-Status`` because only the
    proxy can reach it; tests play the proxy's role.
    """
    return TestClient(
        app,
        headers={"X-PF-User-ID": str(user_id), "X-PF-User-Status": "ACTIVE"},
        raise_server_exceptions=raise_server_exceptions,
    )
