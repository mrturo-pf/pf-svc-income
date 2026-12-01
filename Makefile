# ============================================================================
# pf-svc-income - Chilean payroll and income microservice
# ============================================================================

# Service configuration (REQUIRED by common.mk)
APP_PORT := 8000
APP_MODULE := payroll.interfaces.api.main:app

# Include shared targets from pf-svc-common/
include ../pf-svc-common/make/common.mk

# ============================================================================
# Service-specific variables
# ============================================================================

DB_CONTAINER ?= pf-db-db-1
PF_SVC_INCOME_DATABASE_URL ?= postgresql+asyncpg://pf_db:pf_db@localhost:5432/pf_db
PF_SVC_REFERENCE_URL ?= http://localhost:8001
PF_SVC_API_KEY ?= change-me-before-use

# ============================================================================
# Service-specific targets
# ============================================================================

.PHONY: env-write
env-write: ## Write .env file with service-specific defaults (delegates to scripts/write_env.sh)
	@PF_SVC_INCOME_DATABASE_URL="$(PF_SVC_INCOME_DATABASE_URL)" \
		PF_SVC_REFERENCE_URL="$(PF_SVC_REFERENCE_URL)" \
		PF_SVC_API_KEY="$(PF_SVC_API_KEY)" \
		CORPORATIVE_PIP_INDEX="$(CORPORATIVE_PIP_INDEX)" \
		CORPORATIVE_NPM_REGISTRY="$(CORPORATIVE_NPM_REGISTRY)" \
		CORPORATIVE_PROXY="$(CORPORATIVE_PROXY)" \
		ENV_FILE="$(ENV_FILE)" \
		./scripts/write_env.sh >/dev/null
	@echo "  $(ENV_FILE) written"

.PHONY: local-up
local-up: ## Start full local stack (DB verification, env, deps, API)
	APP_PORT="$(APP_PORT)" \
		VENV="$(VENV)" \
		DB_CONTAINER="$(DB_CONTAINER)" \
		PF_SVC_INCOME_DATABASE_URL="$(PF_SVC_INCOME_DATABASE_URL)" \
		PF_SVC_REFERENCE_URL="$(PF_SVC_REFERENCE_URL)" \
		PF_SVC_API_KEY="$(PF_SVC_API_KEY)" \
		CORPORATIVE_PIP_INDEX="$(CORPORATIVE_PIP_INDEX)" \
		CORPORATIVE_NPM_REGISTRY="$(CORPORATIVE_NPM_REGISTRY)" \
		CORPORATIVE_PROXY="$(CORPORATIVE_PROXY)" \
		ENV_FILE="$(ENV_FILE)" \
		./scripts/local_stack.sh

# Override clean to add service-specific artifacts
.PHONY: clean
clean: clean-common ## Remove build artifacts, caches, and service-specific files
	rm -f payroll-dashboard.html
	find . -maxdepth 1 -name "*.pdf" -delete

# Ensure the shared reinstall workflow uses this service's clean first.
.PHONY: reinstall
reinstall: clean ## Run local cleanup, then the shared dependency installation
