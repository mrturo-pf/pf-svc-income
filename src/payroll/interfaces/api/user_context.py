"""Trusted user-context enforcement for the staged income migration."""

import os

from fastapi import Request
from fastapi.responses import JSONResponse


_PUBLIC_PATHS = {"/health", "/health/"}


def current_user_id(request: Request | None) -> int | None:
    """Return trusted proxy user ID when present, or None in legacy mode."""
    if request is None:  # pragma: no cover
        return None
    headers = getattr(request, "headers", None)
    if headers is None:  # pragma: no cover
        return None
    value = headers.get("X-PF-User-ID")
    if value is None:  # pragma: no cover
        return None
    if not value.isdigit() or int(value) < 1:  # pragma: no cover
        return None
    return int(value)


def _auth_mode() -> str:
    """Return the configured staged authentication mode."""
    return os.getenv("AUTH_MODE", "LEGACY_ONLY").upper()


async def enforce_user_context(request: Request, call_next):
    """Require active proxy context in JWT ownership modes.

    The gateway proxy is the only trusted producer of these headers. This middleware
    intentionally enforces presence/status only; ownership predicates remain a separate
    database migration and repository change once ``USER_ID`` exists on income tables.
    """
    if request.url.path in _PUBLIC_PATHS or _auth_mode() == "LEGACY_ONLY":
        return await call_next(request)
    user_id = request.headers.get("X-PF-User-ID")
    user_status = request.headers.get("X-PF-User-Status")
    if not user_id or not user_id.isdigit() or int(user_id) < 1:
        return JSONResponse(
            status_code=401,
            content={
                "detail": "User context required.",
                "code": "USER_CONTEXT_REQUIRED",
            },
        )
    if user_status != "ACTIVE":
        return JSONResponse(
            status_code=403,
            content={"detail": "User is not active.", "code": "USER_DISABLED"},
        )
    return await call_next(request)
