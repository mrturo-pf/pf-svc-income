# ── builder stage ────────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN pip install --upgrade pip --no-cache-dir

# Install runtime dependencies only (no [dev] extras).
# Regular (non-editable) install places the package in venv/site-packages,
# so the final stage does not need to carry the src/ tree.
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

# ── final stage ──────────────────────────────────────────────────────────────
FROM python:3.12-slim AS final

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Pull the latest Debian security patches for OS packages baked into the base
# image (gzip, libpcre2, libsqlite3, perl-base, OpenSSL, etc.).
# python:3.12-slim is a floating tag; Trivy's vuln DB updates daily and will flag
# whatever CVEs were published against the image's OS packages since it was last
# rebuilt, even when our own dependencies haven't changed at all. Name OpenSSL
# packages explicitly because a generic upgrade can leave them behind when the
# base image and repository metadata are temporarily out of sync.
RUN apt-get update \
    && apt-get install --only-upgrade --no-install-recommends -y \
      zlib1g openssl libssl3t64 openssl-provider-legacy \
    && apt-get upgrade -y \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Runtime: installed package only.
# Migrations are managed by pf-db — this image ships no migration tooling.
COPY --from=builder /opt/venv /opt/venv

# The image does not use pip, setuptools, or msgpack at runtime. Their
# vendored metadata can trigger known HIGH severity CVEs in Trivy
# (CVE-2025-47273, GHSA-6v7p-g79w-8964), so remove the unused tooling and
# its package metadata from both the copied venv and the base image.
# Keep the filesystem sweep broad because package locations vary between
# Python slim image revisions.
RUN /usr/local/bin/pip uninstall -y setuptools msgpack 2>/dev/null || true; \
    find /opt /usr -xdev -depth \
      \( -iname 'pip*' -o -iname 'setuptools*' -o -iname 'msgpack*' \
         -o -iname '_distutils_hack' -o -iname 'pkg_resources' \) \
      -print -exec rm -rf {} +; \
    true

RUN useradd --no-create-home --shell /bin/false appuser
USER appuser

# Cloud Run injects PORT at runtime; default to 8000 for local runs.
# Uses shell form (via sh -c) to allow ${PORT:-8000} variable expansion
# while properly forwarding OS signals via exec.
ENTRYPOINT ["sh", "-c"]
CMD ["exec uvicorn payroll.interfaces.api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
