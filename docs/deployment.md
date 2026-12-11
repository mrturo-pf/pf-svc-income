# Deployment Guide

CI/CD pipeline, Google Cloud Run deployment, and production configuration for pf-svc-income.

## Overview

The service is deployed to **Google Cloud Run** via **GitHub Actions** (`.github/workflows/deploy.yml`).

**Key characteristics:**
- Automatic deployment on push to `main` after the pull request is merged
- Controlled manual deployment is also available through `workflow_dispatch` and must be
  treated as an explicit production operation
- Trivy security scanning (blocks on CRITICAL/HIGH vulnerabilities)
- Multi-stage Docker build with non-root final image
- Scale-to-zero configuration (min 0 instances)
- Shared database managed by [pf-db](https://github.com/mrturo-pf/pf-db)

## Pipeline jobs

`.github/workflows/deploy.yml` is a thin caller — it does **not** define jobs itself.
It delegates the entire pipeline to a shared reusable workflow in `pf-svc-common`:

```yaml
jobs:
  deploy:
    uses: mrturo-pf/pf-svc-common/.github/workflows/deploy-reusable.yml@main
    with:
      repo_name: pf-svc-income
    secrets: inherit
```

The real pipeline lives in `pf-svc-common/.github/workflows/deploy-reusable.yml` and runs
six jobs. The merge to the protected `main` branch is the release approval; no
additional production approval gate is used.

| Job | Trigger | Action |
|---|---|---|
| `test` | PR + push `main` | lint, vulture, mypy, jscpd, pytest+coverage |
| `build` | PR + push `main` | Docker build, Trivy scan (SARIF + blocking gate on CRITICAL/HIGH) |
| `deploy` | push `main` after merge or approved `workflow_dispatch` | push image to AR, deploy Cloud Run (`GCP` environment) |
| `smoke-test` | successful deploy | call `/health` on the private Cloud Run service with an identity token (`smoke_requires_auth`) |
| `notify-failure` | any job failure on `main` | SMTP failure email |
| `notify-success` | successful deploy | SMTP success email |

### Workflow

```
PR opened/updated
  └─> test job
        └─> build job (scan only, no push)

Push to main after merge
  └─> test job
        └─> build job (scan + upload artifact)
              └─> deploy job (push to AR, deploy to Cloud Run)
                    ├─> smoke-test
                    ├─> notify-failure (on error)
                    └─> notify-success (on success)

Manual `workflow_dispatch`
  └─> the same validation, build, deploy, and smoke-test sequence

Manual deployment is reserved for an explicitly authorized operator and must be
monitored by run ID. The deployer does not mutate Secret Manager IAM; runtime access
must be provisioned by the dedicated GCP setup process before deployment.
```

## API Gateway facade

The current GCP facade is:

```text
https://pf-svc-88uq0qjn.uc.gateway.dev/income/*
```

Public clients enter through the gateway with the gateway-owned `X-API-Key` and
`X-Request-ID`. Income-to-reference calls do not traverse the public gateway: the
runtime uses the direct reference Cloud Run URL and a Google identity token. Direct
Cloud Run URLs remain IAM-protected rollback/diagnostic paths.

## Request correlation

Every request receives a canonical UUIDv4 `X-Request-ID` before authentication. The
same `request_id` is bound to structlog context, returned in the response, and forwarded
on each call to `pf-svc-reference`; retries reuse it. Invalid, duplicate, comma-separated,
or oversized values fail with `400`; absent values are generated. Search application
logs by the structured `request_id` field, for example:

```text
resource.type="cloud_run_revision"
jsonPayload.request_id="550e8400-e29b-41d4-a716-446655440000"
```

## Pipeline invariants

**Never violate these rules:**

1. **Cost first, always** — any new cloud resource, scaling setting, or paid feature must
   default to the cheapest viable option (scale-to-zero, free tooling over paid add-ons,
   external DB over Cloud SQL when viable, on-demand over always-on). Every rule below
   this one is, in practice, a concrete instance of this principle.

2. **Migrations before traffic** — the `pf-db` Cloud Run Job must apply all pending migrations before either service receives traffic. pf-svc-income ships no migration tooling.

3. **DB URL via `--set-secrets` only** — never `--set-env-vars`
   ```bash
   #  Correct
   --set-secrets=PF_SVC_INCOME_DATABASE_URL=PF_SVC_INCOME_DATABASE_URL:latest
   
   #  Wrong (exposes secret in gcloud describe)
   --set-env-vars=PF_SVC_INCOME_DATABASE_URL=postgresql://...
   ```

4. **AR scanning stays disabled** — pipeline uses Trivy (~$5/month if enabled)
   ```bash
   # Artifact Registry scanning is intentionally disabled
   # Trivy runs in the pipeline instead (free, faster)
   ```

5. **`--min-instances=0`** — intentional scale-to-zero; do not change without approval
   - Zero compute cost when idle
   - Cold starts acceptable for this use case

6. **Image tagged with both `github.sha` and `latest`** — deploy references SHA, not `latest`
   ```bash
   # Both tags are pushed
   us-central1-docker.pkg.dev/PROJECT/pf-svc-income/app:abc123def
   us-central1-docker.pkg.dev/PROJECT/pf-svc-income/app:latest
   
   # Deploy uses SHA for immutability
   --image=us-central1-docker.pkg.dev/PROJECT/pf-svc-income/app:abc123def
   ```

7. **Non-root container** — Dockerfile switches to `appuser` in final stage
   ```dockerfile
   # Final stage runs as non-root
   USER appuser
   CMD ["uvicorn", "payroll.interfaces.api.main:app", ...]
   ```

8. **Multi-stage build** — final stage copies only the venv; do not add `COPY alembic.ini`, `COPY alembic`, or `COPY src ./src`
   ```dockerfile
   #  Correct (only venv)
   COPY --from=builder /app/.venv /app/.venv
   
   #  Wrong (duplicates source, breaks PATH)
   COPY src ./src
   ```

## GitHub Secrets

Configure the following secrets in the repository (Settings → Secrets and variables → Actions):

| Secret | Required | Description |
|---|:---:|---|
| `GCP_SA_KEY` |  | Service-account JSON key with roles: `roles/run.admin`, `roles/iam.serviceAccountUser`, `roles/artifactregistry.writer` |
| `GCP_PROJECT_ID` |  | GCP project ID (e.g., `my-project-123`) |
| `PF_SVC_INCOME_DATABASE_URL` |  | Database connection string stored in Secret Manager and injected into Cloud Run at runtime |
| `GCP_CLOUD_SQL_INSTANCE` | optional | Cloud SQL instance in `PROJECT:REGION:INSTANCE` format (leave empty for external DB) |
| `MAIL_SERVER` |  | SMTP server hostname (e.g., `smtp.gmail.com`) |
| `MAIL_PORT` |  | SMTP port (e.g., `587` for STARTTLS) |
| `MAIL_USERNAME` |  | SMTP username / sender address |
| `MAIL_PASSWORD` |  | SMTP password or app-specific password |
| `MAIL_FROM` |  | Sender display address (e.g., `pf-svc-income CI <you@gmail.com>`) |
| `MAIL_TO` |  | Recipient address(es), comma-separated |

> **pf-svc-reference connectivity is automatic.** `PF_SVC_REFERENCE_URL` is not a secret you
> configure -- the deploy pipeline injects the direct pf-svc-reference Cloud Run URL as
> a plain env var. The runtime authenticates that backend call with a Google identity
> token; no client API key is sent to reference. The legacy `PF_SVC_API_KEY` secret was
> retired: `deploy.yml` sets `api_key_secret_name: ''`, so the reusable workflow removes any
> stale binding and mounts no API key.

### Runtime authentication and probes

- Traffic reaches the service only through API Gateway and `pf-svc-gateway-proxy`, which
  forwards trusted `X-PF-User-ID`/`X-PF-User-Status` headers. See
  [Authentication and ownership](api.md#authentication-and-ownership).
- `AUTH_MODE` is read at runtime; the code default is `LEGACY_ONLY` and production is
  intended to run `USER_ONLY`. `deploy.yml` does **not** currently set `AUTH_MODE`, so a
  redeploy relies on the value already configured on the Cloud Run service
  (`--set-env-vars` in the reusable workflow replaces the full variable set, so verify it
  after deployment).
- Cloud Run native startup and liveness probes call the public `/health` route; probes
  bypass IAM and the route needs no user context.

### Database options

The pipeline supports two database configurations:

**Option A — External DB** (Neon, Supabase, etc.):
- Set `PF_SVC_INCOME_DATABASE_URL` in Secret Manager pointing to the external host
- Leave `GCP_CLOUD_SQL_INSTANCE` **empty**

**Option B — Cloud SQL**:
- Set `PF_SVC_INCOME_DATABASE_URL` in Secret Manager with `localhost` (proxy sidecar handles connection)
- Set `GCP_CLOUD_SQL_INSTANCE=PROJECT:us-central1:pf-db`
- Pipeline adds Cloud SQL proxy sidecar automatically

## Cloud Run configuration

| Setting | Value | Notes |
|---|---|---|
| **Region** | `us-central1` | Must match Artifact Registry region |
| **Min instances** | `0` | Scale to zero when idle |
| **Max instances** | `2` | Prevent runaway scaling |
| **Concurrency** | `80` | Explicitly preserves the current Cloud Run effective setting |
| **Request timeout** | `300s` | Explicitly preserves the current Cloud Run effective setting |
| **Memory** | `512 MiB` | Sufficient for payroll workloads |
| **CPU** | `1` | Single vCPU |
| **Port** | `8000` | FastAPI default (Cloud Run injects `PORT` env var) |
| **Service account** | `pf-svc-income@<PROJECT>.iam.gserviceaccount.com` | Needs `roles/secretmanager.secretAccessor` |
| **Secrets** | `PF_SVC_INCOME_DATABASE_URL` injected as runtime env `PF_SVC_INCOME_DATABASE_URL` | Never use `--set-env-vars` |

The application database engine uses the approved `pf-db` connection contract:
`pool_size=5`, `max_overflow=0`, `pool_pre_ping=True`, and
`pool_recycle=300`. With the Cloud Run maximum of two instances, the service
has an upper bound of ten database connections per revision.


The Cloud Run service account needs:

```bash
# Allow reading secrets at runtime
gcloud projects add-iam-policy-binding PROJECT_ID \
  --member="serviceAccount:pf-svc-income@PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

## One-time GCP setup

See the comment block at the top of `.github/workflows/deploy.yml` for the full bootstrap sequence:

1. Enable APIs (`run.googleapis.com`, `artifactregistry.googleapis.com`, `secretmanager.googleapis.com`)
2. Create Artifact Registry repository (`us-central1`, format `docker`, name `pf-svc-income`)
3. Create Secret Manager secret (`pf-db-url`) with connection string
4. Create service account for Cloud Run with `roles/secretmanager.secretAccessor`
5. Grant GitHub Actions service account necessary roles
6. Configure GitHub Secrets

## Manual deployment

If you need to deploy manually (e.g., for testing):

```bash
# 1. Authenticate
gcloud auth login
gcloud config set project PROJECT_ID

# 2. Build and push
docker build -t us-central1-docker.pkg.dev/PROJECT_ID/pf-svc-income/app:manual .
docker push us-central1-docker.pkg.dev/PROJECT_ID/pf-svc-income/app:manual

# 3. Deploy
gcloud run deploy pf-svc-income \
  --image=us-central1-docker.pkg.dev/PROJECT_ID/pf-svc-income/app:manual \
  --region=us-central1 \
  --platform=managed \
  --set-secrets=PF_SVC_INCOME_DATABASE_URL=PF_SVC_INCOME_DATABASE_URL:latest \
  --min-instances=0 \
  --max-instances=2 \
  --memory=512Mi \
  --cpu=1 \
  --port=8000 \
  --service-account=pf-svc-income@PROJECT_ID.iam.gserviceaccount.com \
  --allow-unauthenticated
```

## Rollback

Cloud Run keeps previous revisions. To rollback:

```bash
# List revisions
gcloud run revisions list --service=pf-svc-income --region=us-central1

# Rollback to a specific revision
gcloud run services update-traffic pf-svc-income \
  --region=us-central1 \
  --to-revisions=pf-svc-income-00042-abc=100
```

## Monitoring

### Logs

```bash
# Stream logs
gcloud run services logs tail pf-svc-income --region=us-central1

# View in Cloud Console
# https://console.cloud.google.com/run/detail/us-central1/pf-svc-income/logs
```

### Metrics

```bash
# Request count, latency, error rate
gcloud monitoring dashboards list
```

### Alerts

Configure alerts in Cloud Monitoring for:
- Error rate > 5%
- p99 latency > 2s
- Instance count (should scale to 0 when idle)

## Troubleshooting

### Deployment fails: "Image not found"

**Cause:** Image push to Artifact Registry failed or used wrong tag.

**Solution:**
```bash
# Verify image exists
gcloud artifacts docker images list us-central1-docker.pkg.dev/PROJECT_ID/pf-svc-income
```

### Deployment fails: "Service account does not have permission"

**Cause:** Cloud Run service account lacks `roles/secretmanager.secretAccessor`.

**Solution:**
```bash
gcloud projects add-iam-policy-binding PROJECT_ID \
  --member="serviceAccount:pf-svc-income@PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

### Service returns 500: "Database connection failed"

**Cause:** `PF_SVC_INCOME_DATABASE_URL` secret is incorrect or database is unreachable.

**Solution:**
1. Verify secret value in Secret Manager
2. If using Cloud SQL, ensure proxy sidecar is configured
3. Check pf-db is accepting connections

### Trivy scan blocks deployment

**Cause:** Critical or high-severity vulnerabilities detected.

**Solution:**
1. Update base image in Dockerfile (`python:3.12-slim` → newer version)
2. Update dependencies in `pyproject.toml`
3. Run `make reinstall` locally and retest
4. If vulnerability is in transitive dependency, check for newer versions

## Versioning

Deployments are tagged with **SemVer** based on commit history:

- **Major** (1.0.0 → 2.0.0): Breaking API changes
- **Minor** (1.0.0 → 1.1.0): New features, backward-compatible
- **Patch** (1.0.0 → 1.0.1): Bug fixes

Use **Conventional Commits** to trigger semantic versioning:
- `feat:` → minor bump
- `fix:` → patch bump
- `feat!:` or `BREAKING CHANGE:` → major bump

See [AGENTS.md](../AGENTS.md#versioning-and-operations) for commit conventions.
