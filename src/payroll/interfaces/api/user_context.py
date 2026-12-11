"""Trusted user-context enforcement for the staged income migration."""

import os
import re
from collections.abc import Sequence

from fastapi import Request
from fastapi.responses import JSONResponse


_PUBLIC_PATHS = {"/health", "/health/"}
_USER_ID_HEADER = "X-PF-User-ID"
_MAX_USER_ID = 2**63 - 1
# Canonical positive decimal digits only: no sign, padding, or non-ASCII digits.
_USER_ID_PATTERN = re.compile(r"[1-9][0-9]{0,18}")
USER_CONTEXT_REQUIRED_BODY = {
    "detail": "User context required.",
    "code": "USER_CONTEXT_REQUIRED",
}


class UserContextRequiredError(Exception):
    """Raised when the trusted proxy user context is missing or malformed."""


def parse_user_id_header(values: Sequence[str]) -> int:
    """Parse exactly one canonical positive ``BIGINT`` user id.

    Raises UserContextRequiredError when the header is missing, repeated, not
    ``[1-9][0-9]{0,18}``, or larger than PostgreSQL's ``BIGINT`` maximum.
    """
    if len(values) != 1 or _USER_ID_PATTERN.fullmatch(values[0]) is None:
        raise UserContextRequiredError(_USER_ID_HEADER)
    user_id = int(values[0])
    if user_id > _MAX_USER_ID:
        raise UserContextRequiredError(_USER_ID_HEADER)
    return user_id


def read_user_id(request: Request) -> int:
    """Read the authenticated user id from the request's trusted header."""
    return parse_user_id_header(request.headers.getlist(_USER_ID_HEADER.lower()))


def _auth_mode() -> str:
    """Return the configured staged authentication mode."""
    return os.getenv("AUTH_MODE", "LEGACY_ONLY").upper()


async def enforce_user_context(request: Request, call_next):
    """Require active proxy context in JWT ownership modes.

    The gateway proxy is the only trusted producer of these headers. This middleware
    enforces presence/status only (and is not installed yet); ownership predicates
    live in the repositories, fed by the ``get_current_user_id`` dependency.
    """
    if request.url.path in _PUBLIC_PATHS or _auth_mode() == "LEGACY_ONLY":
        return await call_next(request)
    try:
        read_user_id(request)
    except UserContextRequiredError:
        return JSONResponse(status_code=401, content=USER_CONTEXT_REQUIRED_BODY)
    if request.headers.get("X-PF-User-Status") != "ACTIVE":
        return JSONResponse(
            status_code=403,
            content={"detail": "User is not active.", "code": "USER_DISABLED"},
        )
    return await call_next(request)
