"""User A can never read, update, or delete user B's rows (real PostgreSQL).

A foreign id must behave exactly like a missing id: 404, never 403, and the
owner's rows stay untouched.
"""

from collections.abc import Callable
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from helpers.http_client import trusted_client
from helpers.ownership_db import IncomeDb, UserRows

_Attempt = Callable[[TestClient, UserRows, int], Any]


def _template_body(employer_id: int) -> dict[str, Any]:
    """Build a valid template update payload."""
    return {
        "employer_id": employer_id,
        "employer_match_pattern": "HIJACKED",
        "fields": [{"pdf_label_pattern": "x", "concept_code": "SALARY_BASE"}],
    }


def _empty_employer(db: IncomeDb, user_id: int, name: str) -> int:
    """Insert an employer with no contracts or periods."""
    return db.value(
        'INSERT INTO "INC_EMPLOYER" ("USER_ID", name, country_code) '
        "VALUES ($1, $2, 'CL') RETURNING id",
        user_id,
        f"{name} {user_id}",
    )


# Each attempt receives the acting client, the victim's rows, and a spare
# employer id owned by the actor (no contracts/periods).
FOREIGN_ATTEMPTS: dict[str, _Attempt] = {
    "get_period": lambda c, b, own: c.get(f"/payroll/{b.period_id}"),
    "delete_period": lambda c, b, own: c.delete(f"/payroll/{b.period_id}"),
    "delete_periods_batch": lambda c, b, own: c.request(
        "DELETE", "/payroll", json={"period_ids": [b.period_id]}
    ),
    "update_employer": lambda c, b, own: c.post(
        "/payroll/employers",
        json={
            "employers": [
                {"id": b.employer_id, "name": "Hijacked", "country_code": "CL"}
            ]
        },
    ),
    "delete_employers": lambda c, b, own: c.request(
        "DELETE", "/payroll/employers", json={"ids": [b.employer_id]}
    ),
    "update_contract": lambda c, b, own: c.post(
        "/payroll/contracts",
        json={
            "contracts": [
                {
                    "id": b.contract_id,
                    "employer_id": own,
                    "started_at": "2024-01-01",
                    "is_indefinite": True,
                    "position": "Hijacked",
                }
            ]
        },
    ),
    "contract_on_foreign_employer": lambda c, b, own: c.post(
        "/payroll/contracts",
        json={
            "contracts": [
                {
                    "employer_id": b.employer_id,
                    "started_at": "2020-01-01",
                    "ended_at": "2020-12-31",
                    "is_indefinite": False,
                }
            ]
        },
    ),
    "delete_contracts": lambda c, b, own: c.request(
        "DELETE", "/payroll/contracts", json={"ids": [b.contract_id]}
    ),
    "get_template": lambda c, b, own: c.get(f"/payroll/templates/{b.template_id}"),
    "update_template": lambda c, b, own: c.put(
        f"/payroll/templates/{b.template_id}", json=_template_body(own)
    ),
    "deactivate_template": lambda c, b, own: c.delete(
        f"/payroll/templates/{b.template_id}"
    ),
}


def _victim_state(db: IncomeDb, rows: UserRows) -> dict[str, Any]:
    """Capture everything the attempts above could have altered."""
    user = rows.user_id
    return {
        "employers": [
            tuple(r)
            for r in db.fetch(
                'SELECT id, name, country_code FROM "INC_EMPLOYER" '
                'WHERE "USER_ID" = $1 ORDER BY id',
                user,
            )
        ],
        "contracts": [
            tuple(r)
            for r in db.fetch(
                "SELECT id, employer_id, started_at, ended_at, position "
                'FROM "INC_EMP_CONT" WHERE "USER_ID" = $1 ORDER BY id',
                user,
            )
        ],
        "periods": db.count("INC_PAYROLL", '"USER_ID" = $1', user),
        "items": db.count("INC_PAY_ITEM", '"USER_ID" = $1', user),
        "health_snapshots": db.count("INC_PAY_PRD_HLTH", '"USER_ID" = $1', user),
        "templates": [
            tuple(r)
            for r in db.fetch(
                "SELECT id, employer_match_pattern, is_active, version, updated_at "
                'FROM "INC_PAY_PDF_TEMPLATE" WHERE "USER_ID" = $1',
                user,
            )
        ],
        "template_fields": db.count(
            "INC_PAY_PDF_TEMPLATE_FIELD", "template_id = $1", rows.template_row_id
        ),
    }


@pytest.mark.parametrize("name", sorted(FOREIGN_ATTEMPTS))
def test_foreign_ids_behave_like_missing_ids(
    name: str,
    db: IncomeDb,
    db_app: FastAPI,
    users: tuple[UserRows, UserRows],
) -> None:
    """User A gets 404 on B's ids and B's rows are left unchanged."""
    user_a, user_b = users
    own_employer = _empty_employer(db, user_a.user_id, "Spare")
    before = _victim_state(db, user_b)

    response = FOREIGN_ATTEMPTS[name](
        trusted_client(db_app, user_a.user_id), user_b, own_employer
    )

    assert response.status_code == 404, response.text
    assert _victim_state(db, user_b) == before


def test_foreign_period_error_is_indistinguishable_from_a_missing_one(
    db_app: FastAPI, users: tuple[UserRows, UserRows]
) -> None:
    """The 404 body does not reveal whether the foreign id exists."""
    user_a, user_b = users
    client = trusted_client(db_app, user_a.user_id)
    missing_id = user_b.period_id + 10_000

    foreign = client.get(f"/payroll/{user_b.period_id}").json()
    missing = client.get(f"/payroll/{missing_id}").json()

    assert foreign["detail"].replace(str(user_b.period_id), "ID") == missing[
        "detail"
    ].replace(str(missing_id), "ID")


def test_template_cannot_be_created_for_a_foreign_employer(
    db_app: FastAPI, users: tuple[UserRows, UserRows]
) -> None:
    """A foreign employer id is rejected like an unknown employer."""
    user_a, user_b = users
    response = trusted_client(db_app, user_a.user_id).post(
        "/payroll/templates",
        json={**_template_body(user_b.employer_id), "template_id": "tpl-foreign"},
    )

    assert response.status_code == 400
    assert "Unknown employer_id" in response.json()["detail"]


def test_list_endpoints_only_return_the_callers_rows(
    db_app: FastAPI, users: tuple[UserRows, UserRows]
) -> None:
    """Every collection endpoint is scoped to the calling user."""
    user_a, user_b = users
    client = trusted_client(db_app, user_a.user_id)

    employers = client.get("/payroll/employers").json()
    contracts = client.get("/payroll/contracts").json()
    templates = client.get("/payroll/templates?include_inactive=true").json()
    pension_plans = client.get("/reference-data/pension-plans").json()
    health_plans = client.get("/reference-data/health-plans").json()
    export = client.get("/payroll/spreadsheet").text

    assert [e["id"] for e in employers] == [user_a.employer_id]
    assert [c["id"] for c in contracts] == [user_a.contract_id]
    assert [t["template_id"] for t in templates] == [user_a.template_id]
    assert [p["id"] for p in pension_plans] == [user_a.pension_plan_id]
    assert [p["id"] for p in health_plans] == [user_a.health_plan_id]
    assert user_a.employer_name in export
    assert user_b.employer_name not in export


@pytest.mark.parametrize(
    ("name", "expected_status"),
    [
        ("get_period", 200),
        ("delete_period", 204),
        ("delete_periods_batch", 204),
        ("update_employer", 200),
        ("update_contract", 200),
        ("get_template", 200),
        ("update_template", 200),
        ("deactivate_template", 200),
    ],
)
def test_owner_can_use_their_own_ids(
    name: str,
    expected_status: int,
    db: IncomeDb,
    db_app: FastAPI,
    users: tuple[UserRows, UserRows],
) -> None:
    """The same calls succeed for the owner (positive control)."""
    _, user_b = users
    own_spare = _empty_employer(db, user_b.user_id, "Spare")
    if name == "update_contract":
        # Same call shape as the foreign attempt, aimed at B's own contract.
        own_spare = user_b.employer_id

    response = FOREIGN_ATTEMPTS[name](
        trusted_client(db_app, user_b.user_id), user_b, own_spare
    )

    assert response.status_code == expected_status, response.text


def test_owner_can_delete_their_empty_employer_and_contract(
    db: IncomeDb, db_app: FastAPI, users: tuple[UserRows, UserRows]
) -> None:
    """Employer and contract batch deletion works for the owner."""
    _, user_b = users
    employer_id = _empty_employer(db, user_b.user_id, "Disposable")
    contract_id = db.value(
        'INSERT INTO "INC_EMP_CONT" ("USER_ID", employer_id, started_at, '
        "is_indefinite) VALUES ($1, $2, '2024-01-01', TRUE) RETURNING id",
        user_b.user_id,
        employer_id,
    )
    client = trusted_client(db_app, user_b.user_id)

    contract_response = client.request(
        "DELETE", "/payroll/contracts", json={"ids": [contract_id]}
    )
    employer_response = client.request(
        "DELETE", "/payroll/employers", json={"ids": [employer_id]}
    )

    assert (contract_response.status_code, employer_response.status_code) == (204, 204)
    assert db.count("INC_EMP_CONT", "id = $1", contract_id) == 0
    assert db.count("INC_EMPLOYER", "id = $1", employer_id) == 0
