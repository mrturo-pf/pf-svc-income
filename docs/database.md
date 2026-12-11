# Database Guide

Database connection, schema ownership, and local development workflow for pf-svc-income.

## Overview

pf-svc-income **does not manage its own database**. Schema and migrations are owned by **[pf-db](https://github.com/mrturo-pf/pf-db)** — a separate repository that serves as the single source of truth for all PostgreSQL objects shared across the PF ecosystem.

**Key facts:**
- pf-svc-income only holds **SQLAlchemy ORM models** and **repositories**
- Schema changes require a migration in **pf-db** (coordinate with pf-db maintainers)
- Local development uses a shared PostgreSQL instance managed by pf-db
- Production uses the same shared database (Neon, Supabase, or Cloud SQL)

## Connection

### Environment variable

The database connection is configured via the `PF_SVC_INCOME_DATABASE_URL` environment variable:

```bash
# Local (default in .env.example)
PF_SVC_INCOME_DATABASE_URL=postgresql+asyncpg://pf_db:pf_db@localhost:5432/pf_db

# Production (injected via Secret Manager)
PF_SVC_INCOME_DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname
```

### Session management

All database access uses **async sessions** via `infrastructure/db/session.py`:

```python
from payroll.infrastructure.db.session import SessionLocal

async with SessionLocal() as session:
    # Use session here
    result = await session.execute(select(PayrollPeriod))
```

**Never create sessions manually** — always use `SessionLocal()` context manager.

## Local database setup

### Step 1: Start pf-db

Navigate to the pf-db repository and start the PostgreSQL container:

```bash
cd ../pf-db
make local-up        # start postgres + apply schema + load base seed
# or
make local-up-test   # same + test fixtures (plans, insurance providers)
```

This starts a PostgreSQL 16 container on `localhost:5432` with:
- All tables created
- Base seed data loaded (REF_RATE_UNIT, institutions, caps, brackets, concepts)
- Test fixtures loaded (if using `make local-up-test`)

### Step 2: Start pf-svc-income

Navigate back to pf-svc-income and start the service:

```bash
cd ../pf-svc-income
make local-up        # verifies pf-db is running, writes .env, runs API
```

The `make local-up` target:
1. Checks if pf-db postgres is running (fails if not)
2. Writes `.env` with default local values if it doesn't exist
3. Installs dependencies if `.venv` is missing
4. Starts the FastAPI server

## Table ownership

pf-svc-income **owns** the following tables (writes allowed):

### Core payroll tables

| Table | Description |
|---|---|
| `INC_EMPLOYER` | Employer entities |
| `INC_PAYROLL` | Payroll periods (month/year + payment date) |
| `INC_PAY_PRD_HLTH` | Health plan selections per period |
| `INC_PAY_PRD_COMP` | Complementary insurance per period |
| `INC_PAY_CONCEPT` | Custom payroll concepts (bonuses, deductions) |
| `INC_PAY_ITEM` | Individual payroll line items |

### Reference data tables

| Table | Description |
|---|---|
| `INC_PENS_INST` | AFP institutions (e.g., Capital, Cuprum, Habitat) |
| `INC_HLTH_INST` | Health institutions (e.g., Fonasa, Isapres) |
| `INC_PENS_PLAN` | Pension plan types |
| `INC_HLTH_PLAN` | Health plan types |
| `INC_CNTRB_CAP` | Monthly contribution caps (UF-based) |
| `INC_COMP_PROV` | Insurance providers |
| `INC_COMP_PLAN` | Insurance plan types |

### Analytics

| View | Type | Description |
|---|---|---|
| `INC_MV_PAY_SUMMARY` | Materialized view | Aggregated payroll summaries |

### User ownership (`USER_ID`)

Ten tables are user-owned and carry `"USER_ID" BIGINT NOT NULL` (FK to `USR_USER(id)`,
`ON DELETE RESTRICT`, pf-db migrations 0027/0028): `INC_EMPLOYER`, `INC_EMP_CONT`,
`INC_PENS_PLAN`, `INC_HLTH_PLAN`, `INC_COMP_PLAN`, `INC_PAYROLL`, `INC_PAY_PRD_HLTH`,
`INC_PAY_PRD_COMP`, `INC_PAY_ITEM`, and `INC_PAY_PDF_TEMPLATE`. `INC_PAY_CONCEPT`,
the institution tables, `INC_CNTRB_CAP`, and `INC_COMP_PROV` are global catalogs without
`USER_ID`.

- The ORM mirrors the schema: `user_id` is `Mapped[int]` with `nullable=False` on those
  ten models. `USR_USER` is declared in the ORM metadata as a reference-only table
  (`models/user_reference.py`, `id` column only) so the foreign keys resolve; this
  service never reads or writes it and pf-db remains the schema owner.
- Every repository of owned tables is constructed with a mandatory `current_user_id`
  (`ValueError` otherwise); all reads, locks, updates, and deletes filter by it and
  every insert sets it. A foreign id is indistinguishable from a missing one (`404`).
  See [Authentication and ownership](api.md#authentication-and-ownership).
- Global uniqueness is unchanged and still crosses users: `INC_EMPLOYER.name` and
  `INC_PAY_PDF_TEMPLATE.template_id` are `UNIQUE` across the whole table, so a name
  already used by another user is rejected on write.

## Tables accessed (read-only)

pf-svc-income **reads** these tables owned by [pf-svc-reference](https://github.com/mrturo-pf/pf-svc-reference):

| Table | Owner | Access method |
|---|---|---|
| `REF_RATE_UNIT` | pf-svc-reference | **HTTP API only** (never direct SQL) |
| `REF_RATE_VALUE` | pf-svc-reference | **HTTP API only** |
| `REF_ECON_INDEX` | pf-svc-reference | **HTTP API only** |
| `REF_TAX_BRCKT` | pf-svc-reference | **HTTP API only** |

**Important:** pf-svc-income accesses financial rates via the **pf-svc-reference HTTP API** — it never queries these tables directly via SQL.

## ORM models

SQLAlchemy models live in `infrastructure/db/models/`:

| File | Tables |
|---|---|
| `payroll.py` | `INC_EMPLOYER`, `INC_PAYROLL`, `INC_PAY_PRD_HLTH`, `INC_PAY_PRD_COMP`, `INC_PAY_CONCEPT`, `INC_PAY_ITEM`, `INC_MV_PAY_SUMMARY` |
| `reference_data.py` | `INC_PENS_INST`, `INC_HLTH_INST`, `INC_PENS_PLAN`, `INC_HLTH_PLAN`, `INC_CNTRB_CAP`, `INC_COMP_PROV`, `INC_COMP_PLAN` |

### Example: Employer model

```python
from datetime import date

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from payroll.infrastructure.db.models.base import Base

class EmployerModel(Base):
    __tablename__ = "INC_EMPLOYER"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    tax_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    started_at: Mapped[date]
```

## Repositories

Repositories implement **port Protocols** from `application/ports/` and live in `infrastructure/db/repositories/`.

### Example: PayrollRepository

```python
from payroll.application.ports.payroll_repository import PayrollRepository
from payroll.infrastructure.db.session import SessionLocal

class SqlAlchemyPayrollRepository:
    """Implementation of PayrollRepository using SQLAlchemy."""
    
    def __init__(self, session_factory) -> None:
        self._session_factory = session_factory
    
    async def find_by_id(self, period_id: int) -> PayrollPeriod | None:
        async with self._session_factory() as session:
            result = await session.execute(
                select(PayrollPeriodModel).where(PayrollPeriodModel.id == period_id)
            )
            model = result.scalar_one_or_none()
            return self._to_entity(model) if model else None
```

## Schema changes

**Never edit ORM models without a corresponding pf-db migration.**

To add a new column or table:

1. **Coordinate with pf-db maintainers** (or create the migration yourself if you own both repos)
2. **Add migration** in `pf-db/alembic/versions/NNNN_description.py`:
   ```python
   def upgrade() -> None:
       op.execute("""
           ALTER TABLE "INC_EMPLOYER"
           ADD COLUMN industry VARCHAR(100);
       """)
   
   def downgrade() -> None:
       op.execute("""
           ALTER TABLE "INC_EMPLOYER"
           DROP COLUMN industry;
       """)
   ```
3. **Apply migration** locally:
   ```bash
   cd ../pf-db
   make migrate
   ```
4. **Update ORM model** in pf-svc-income:
   ```python
   class Employer(Base):
       # ...
       industry: Mapped[str | None] = mapped_column(String(100), nullable=True)
   ```
5. **Run tests** — ensure integration tests pass
6. **Commit both repos** — pf-db migration first, then pf-svc-income model change

## Inspection

### Using psql

Connect to the local database:

```bash
docker exec -it pf-db-postgres psql -U pf_db -d pf_db
```

Common queries:

```sql
-- List all tables
\dt

-- Describe a table
\d "INC_EMPLOYER"

-- Count payroll periods
SELECT COUNT(*) FROM "INC_PAYROLL";

-- Show recent payroll items
SELECT * FROM "INC_PAY_ITEM" ORDER BY id DESC LIMIT 10;
```

### Using Adminer

Start the Adminer web UI (from pf-db):

```bash
cd ../pf-db
make adminer-up
# Open http://localhost:8081
```

Login:
- System: `PostgreSQL`
- Server: `pf-db-postgres`
- Username: `pf_db`
- Password: `pf_db`
- Database: `pf_db`

## Troubleshooting

### Connection errors: "could not connect to server"

**Cause:** pf-db postgres container is not running.

**Solution:**
```bash
cd ../pf-db
docker ps | grep pf-db-postgres
# If not running:
make local-up
```

### Migration errors: "relation does not exist"

**Cause:** pf-db migrations not applied.

**Solution:**
```bash
cd ../pf-db
make migrate  # applies all pending migrations
```

### Integration tests fail: "testcontainers timeout"

**Cause:** Docker daemon not running or resource constraints.

**Solution:**
1. Ensure Docker Desktop is running
2. Increase Docker memory limit (Preferences → Resources → Memory → 4 GB+)
3. Check Docker logs: `docker ps -a`

### ORM model out of sync with database

**Cause:** Database schema changed without updating ORM model.

**Solution:**
1. Check latest pf-db migrations: `cd ../pf-db && git log --oneline alembic/versions/`
2. Update ORM model to match schema
3. Run `make typecheck` to catch type errors

## Production database

In production, pf-svc-income connects to the same shared database instance as pf-svc-reference.

**Database options:**
- **External** (Neon, Supabase): Set `PF_SVC_INCOME_DATABASE_URL` secret in Secret Manager; it is injected as `PF_SVC_INCOME_DATABASE_URL`
- **Cloud SQL**: Set `PF_SVC_INCOME_DATABASE_URL` + `GCP_CLOUD_SQL_INSTANCE` secret; it is injected as `PF_SVC_INCOME_DATABASE_URL`

**Migrations:** The `pf-db` Cloud Run Job applies `alembic upgrade head` before any service receives traffic. See [Deployment Guide](deployment.md#pipeline-invariants) for details.

## See also

- [pf-db README](https://github.com/mrturo-pf/pf-db/blob/main/README.md) — Database repository overview
- [pf-db AGENTS.md](https://github.com/mrturo-pf/pf-db/blob/main/AGENTS.md) — Migration workflow and invariants
- [Development Guide](development.md#database-setup) — Local database setup
- [Deployment Guide](deployment.md#github-secrets) — Production database configuration
