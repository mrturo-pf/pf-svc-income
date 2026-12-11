"""Shared guard for the authenticated-user context of owned-table repositories."""


def require_user_id(current_user_id: object) -> int:
    """Return a positive integer user id or fail loudly.

    Repositories of user-owned tables are never built without an owner: a
    missing id would otherwise turn into an unscoped query.
    """
    if (
        not isinstance(current_user_id, int)
        or isinstance(current_user_id, bool)
        or current_user_id < 1
    ):
        raise ValueError(
            "current_user_id must be a positive integer, got "
            f"{current_user_id!r}; owned-table repositories require an "
            "authenticated user."
        )
    return current_user_id
