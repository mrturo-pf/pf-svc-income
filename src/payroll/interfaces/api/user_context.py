"""Fail-closed trusted user-context enforcement.

pf-svc-gateway-proxy is the only legitimate caller: it validates the user's JWT,
introspects the account status, strips any client-supplied copies, and forwards
``X-PF-User-ID`` and ``X-PF-User-Status``. There is no runtime switch: every
request outside the public paths must carry a valid active context.
"""

import re
from collections.abc import Awaitable, Callable, Sequence
from typing import Any

import structlog
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

_USER_ID_HEADER = "X-PF-User-ID"
_USER_STATUS_HEADER = "X-PF-User-Status"
_ACTIVE_STATUS = "ACTIVE"
_MAX_USER_ID = 2**63 - 1
# Canonical positive decimal digits only: no sign, padding, or non-ASCII digits.
_USER_ID_PATTERN = re.compile(r"[1-9][0-9]{0,18}")
USER_CONTEXT_REQUIRED_BODY = {
    "detail": "User context required.",
    "code": "USER_CONTEXT_REQUIRED",
}
USER_DISABLED_BODY = {"detail": "User is not active.", "code": "USER_DISABLED"}
_HEALTH_PATH = "/health"
logger = structlog.get_logger(__name__)


class UserContextRequiredError(Exception):
    """Raised when the trusted proxy user id is missing or malformed."""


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


def public_paths(app: FastAPI) -> frozenset[str]:
    """Return the only paths served without user context."""
    candidates = (
        _HEALTH_PATH,
        app.docs_url,
        app.redoc_url,
        app.swagger_ui_oauth2_redirect_url,
        app.openapi_url,
    )
    return frozenset(path for path in candidates if path)


def _reject(reason: str, status_code: int, body: dict[str, str]) -> JSONResponse:
    """Log only the reason code and build the rejection response."""
    logger.warning("user_context_rejected", reason_code=reason)
    return JSONResponse(status_code=status_code, content=body)


def install_user_context_middleware(app: FastAPI) -> None:
    """Install the fail-closed user-context middleware.

    Register it BEFORE the request-correlation middleware: Starlette runs the last
    registered HTTP middleware outermost, so correlation wraps these 401/403
    responses and a malformed ``X-Request-ID`` still returns 400 first.
    """

    @app.middleware("http")
    async def user_context_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Require one valid user id and an ACTIVE status on non-public paths."""
        if request.url.path in public_paths(app):
            return await call_next(request)
        try:
            user_id = parse_user_id_header(
                request.headers.getlist(_USER_ID_HEADER.lower())
            )
        except UserContextRequiredError:
            return _reject("user_id_invalid", 401, USER_CONTEXT_REQUIRED_BODY)
        statuses = request.headers.getlist(_USER_STATUS_HEADER.lower())
        if len(statuses) != 1:
            return _reject("user_status_invalid", 401, USER_CONTEXT_REQUIRED_BODY)
        if statuses[0] != _ACTIVE_STATUS:
            return _reject("user_not_active", 403, USER_DISABLED_BODY)
        request.state.user_id = user_id
        return await call_next(request)


def install_user_context_openapi(app: FastAPI) -> None:
    """Document 401/403 on protected operations (never the trusted headers)."""
    base_openapi = app.openapi
    public = public_paths(app)

    def custom_openapi() -> dict[str, Any]:
        schema = base_openapi()
        for path, path_item in schema.get("paths", {}).items():
            if path in public:
                continue
            for operation in path_item.values():
                responses = operation.setdefault("responses", {})
                responses.setdefault(
                    "401",
                    _error_response("User context required.", "USER_CONTEXT_REQUIRED"),
                )
                responses.setdefault(
                    "403", _error_response("User is not active.", "USER_DISABLED")
                )
        app.openapi_schema = schema
        return schema

    app.openapi = custom_openapi  # type: ignore[method-assign]


def _error_response(description: str, code: str) -> dict[str, Any]:
    """Build one OpenAPI error response entry."""
    return {
        "description": description,
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "detail": {"type": "string"},
                        "code": {"type": "string", "enum": [code]},
                    },
                }
            }
        },
    }
