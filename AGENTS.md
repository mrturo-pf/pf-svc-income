# AGENTS.md — pf-svc-income

Ecosystem rules are defined once in the root
[`AGENTS.md`](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md); this file adds
only what is specific to `pf-svc-income`.

## Scope

Chilean payroll simulation and tax calculation suite. Microservice with Hexagonal (Ports & Adapters) architecture and strict financial precision requirements.

## Architecture

Four layers; dependency flows inward only (interfaces → application → domain; infrastructure → application).

```
interfaces/      # FastAPI HTTP adapters in
application/     # Use cases, ports (Protocols), DTOs, services
domain/          # Entities, value objects, domain services — no I/O
infrastructure/  # SQLAlchemy, importers, rate providers (adapters out)
shared/          # Cross-cutting utilities (dates, constants)
```

- `domain/` has zero external dependencies — pure Python dataclasses and domain logic only
- Ports (`application/ports/`) are `typing.Protocol` classes — never import concrete infrastructure types in the application layer
- Use cases are classes with `__init__` accepting port protocols; injected at the interface layer via `interfaces/api/dependencies.py`
- DTOs (`application/dto.py`) are the only data crossing layer boundaries

### Design principles

- Apply DRY, SOLID, Clean Code, DDD — avoid god objects; prefer small, focused classes
- Extract constants/mappings/literals to `shared/`; zero duplication in `src/` or `tests/`
- Thin HTTP interface layers: orchestration logic belongs in use cases, not routes
- Never `assert` for production validation; raise from `application/errors.py`
- No silent fallbacks
- **Cloud cost is always the priority in cloud decisions**: cheapest viable option first
  (scale-to-zero, free tooling over paid add-ons, no over-provisioning). See
  [`docs/deployment.md`](docs/deployment.md#pipeline-invariants) for the concrete rules
  this drives (`--min-instances=0`, Trivy instead of paid AR scanning, external DB option).

## Invariants

### Financial precision

Follow the root [financial-precision rule](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#shared-rules) (`Decimal` in Python, `NUMERIC` in
PostgreSQL). Quantization helpers: `quantize_clp()` and `quantize_utm()` in
`domain/quantizers.py`.

### CLI policy

Do not implement, add, restore, or expand any product-facing CLI command in `pf-svc-income`. Existing development, deployment, and automation commands such as `make` and repository scripts may still be used unless explicitly prohibited. Use the supported HTTP API and existing automation instead. Any exception requires explicit user approval first.

## Contracts

### Gateway entry-point contract

Follow the root [gateway entry-point rule](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#shared-rules). The current direct
income-to-reference client path is transitional; new integration code must use the
gateway facade, and the migration must remove the direct path before final
enforcement.

### Backend request correlation contract

Follow the root [`X-Request-ID` contract](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#shared-rules). In this service, every HTTP request
passes through the request-correlation middleware before authentication, and the
effective ID is bound as `request_id` in structlog.

### Documentation and Postman collection must track reality

- [`docs/api.md`](docs/api.md) must describe every HTTP endpoint this service actually
  exposes. This file documents only the FastAPI surface owned by `pf-svc-income`.
  Adding, removing, or changing an endpoint (path, request/response shape, auth, error
  codes) requires updating `docs/api.md` in the **same change**, not "later" — letting
  it drift is an incomplete change. This isn't hypothetical: a 2026-09-25 documentation
  audit found three HTTP/API surfaces (`POST /payroll/import/pdf-preview`, `POST
  /payroll/import/rows`, and the former `template-test` CLI command) that had already
  shipped, been tested, and been used for multiple sessions before being documented.
  The CLI command has since been removed. If ever unsure whether `docs/api.md` is stale,
  check it against the live `GET /openapi.json`/route definitions before assuming it's
  correct.

- These endpoints are also mirrored in the shared Postman collection in the
  [`pf-postman`](https://github.com/mrturo-pf/pf-postman) repository
  (`pf-ecosystem.postman_collection.json`, with `pf-svc-income-url`, `pf-svc-gateway-url`, and the
  `pf-svc-user-token` authentication variable in the `LOCAL`/`GCP` environments). Update it in a matching
  `pf-postman` pull request; see the root
  [documentation contracts](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#documentation-contracts).

### Database runtime identity

Follow the root [dedicated database identity rule](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#dedicated-database-identities). `pf-svc-income` uses its
own runtime role provisioned by `pf-db`, limited to the approved payroll-domain
objects and required sequences.

## Development

### Code style

- ruff: `extend-select = ["D", "E", "W", "UP"]`, `pep257` convention
- Docstrings required for all modules, classes, and functions only; internal helpers use minimal inline comments
- PEPs: 484 (mypy), 544 (Protocols), 585 (`list[X]`), 604 (`X | None`), 498 (f-strings), 492 (async/await), 621 (pyproject.toml)
- Domain dataclasses: `@dataclass(slots=True)`; frozen value objects add `frozen=True`
- Async throughout; structlog only (`infrastructure/logging/logger.py`) — never `print` or stdlib `logging`

### Development commands

See [`docs/development.md`](docs/development.md) for the complete development workflow:
- `make` commands (install, local-up, check, test, lint, etc.)
- Git hooks (pre-commit, pre-push)
- Testing conventions (stubs, coverage, async)
- Adding a new use case (step-by-step guide)

Quick reference:

```bash
make install               # create .venv, install deps, configure git hooks
make local-up              # start API (requires pf-db running)
make check                 # lint → dead-code → typecheck → dup-check → test → test-cov
```

### Database

See [`docs/database.md`](docs/database.md) for the complete database guide:
- Connection configuration (`PF_SVC_INCOME_DATABASE_URL`)
- Local database setup (pf-db workflow)
- Table ownership (which tables pf-svc-income writes to)
- ORM models and repositories
- Schema changes (coordination with pf-db)
- Database inspection tools (psql, Adminer)

Quick reference:

- **Schema owner:** [pf-db](https://github.com/mrturo-pf/pf-db) (separate repository)
- **Connection:** `postgresql+asyncpg://pf_db:pf_db@localhost:5432/pf_db` (local)
- **Session management:** Always use `async with SessionLocal() as session`
- **Schema changes:** Coordinate with pf-db maintainers; never edit ORM models without a corresponding migration

## Validation

### Test-driven development

Use TDD for all behavioral changes. For new HTTP or application features, use Outside-In TDD: start with an observable API or application behavior test, drive the implementation through ports and use cases, then add focused domain and adapter tests.

Use ATDD for functional requirements and API contracts. Use BDD Given/When/Then scenarios when they clarify business behavior; BDD is complementary to TDD, not a required format for every unit test.

Keep unit tests isolated with typed hand-written stubs and use integration tests for real PostgreSQL and adapter boundaries. Tests must verify meaningful outputs, state, errors, and contracts. Documentation-only, formatting-only, and mechanical refactor changes are exempt from adding tests but must run applicable validation.

## Workflow

### Repository contribution workflow

Work on a dedicated branch and submit every change through a pull request targeting
`main`. Direct pushes, force-pushes, and deletion of `main` are blocked. This
single-maintainer repository does not currently require an additional approval,
but all review conversations must be resolved before merge. Run the documented
quality checks before merging; a merge to `main` is the release input for the
Cloud Run deployment workflow.

### Language policy

Follow the root [language rule](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#shared-rules): English for code, identifiers, comments,
and documentation (official Chilean regulatory terms, source
literals, and seed values may stay in Spanish when translation would change their
meaning).

### GitHub operations

Before any `gh` command, including read-only ones, clear HTTP(S) proxy environment
variables in the same shell (`unset HTTP_PROXY HTTPS_PROXY ALL_PROXY NO_PROXY http_proxy https_proxy all_proxy no_proxy`).
See the root [GitHub and network operations](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#github-and-network-operations) rules.

### CI/CD pipeline

See [`docs/deployment.md`](docs/deployment.md) for the complete deployment guide:
- Pipeline jobs (test, build, deploy, notify)
- Pipeline invariants (migrations before traffic, secrets, scaling, etc.)
- GitHub Secrets configuration
- Cloud Run configuration
- Manual deployment and rollback procedures

Quick reference:

- **Trigger:** Pull requests validate changes; a merge to protected `main` triggers deployment automatically
- **Security:** Trivy scan blocks on CRITICAL/HIGH vulnerabilities
- **Database:** Shared instance managed by [pf-db](https://github.com/mrturo-pf/pf-db); migrations applied before deployment
- **Scaling:** min 0 / max 2 instances (scale-to-zero enabled)

### Versioning and operations

Follow the root [shared rules](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#shared-rules) (SemVer, English Conventional Commits, no
autonomous commit/push/PR/issue) and [GitHub and network operations](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#github-and-network-operations)
(post-push monitoring and network resilience).
