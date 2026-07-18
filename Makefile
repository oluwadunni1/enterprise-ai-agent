# ============================================================
# Enterprise AI Agent — Makefile
# ============================================================
# All commands use `uv run` to ensure the correct venv.
# ============================================================

.PHONY: help setup sync db-up db-down db-reset seed ingest test lint format check

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# --- Environment -----------------------------------------------------------

setup: ## First-time setup: sync deps + create logs dir
	uv sync
	@if not exist logs mkdir logs
	@echo "Setup complete. Copy .env.example to .env and fill in your keys."

sync: ## Sync dependencies from pyproject.toml
	uv sync

# --- Database ---------------------------------------------------------------

db-up: ## Start Postgres via Docker Compose
	docker compose up -d
	@echo "Waiting for Postgres to be healthy..."
	docker compose exec postgres pg_isready -U postgres -d enterprise_agent

db-down: ## Stop Postgres
	docker compose down

db-reset: ## Nuke the database volume and restart fresh
	docker compose down -v
	docker compose up -d

# --- Data -------------------------------------------------------------------

seed: ## Generate company profile + seed the database
	uv run python scripts/generate_company_profile.py
	uv run python scripts/generate_synthetic_db.py

ingest: ## Ingest documents into the vector store
	uv run python scripts/ingest_documents.py

# --- Quality ----------------------------------------------------------------

test: ## Run all tests
	uv run pytest tests/ -v

test-unit: ## Run unit tests only
	uv run pytest tests/unit/ -v

test-integration: ## Run integration tests only
	uv run pytest tests/integration/ -v

lint: ## Lint with ruff
	uv run ruff check .

format: ## Format with ruff
	uv run ruff format .

check: lint test ## Lint + test

# --- Evaluation -------------------------------------------------------------

eval-retrieval: ## Run retrieval evaluation (LangSmith)
	uv run python evals/run_retrieval_eval.py

eval-generation: ## Run generation evaluation (LangSmith)
	uv run python evals/run_generation_eval.py

eval-sql: ## Run SQL correctness evaluation (LangSmith)
	uv run python evals/run_sql_eval.py

eval-rbac: ## Run RBAC guardrail evaluation (LangSmith)
	uv run python evals/run_rbac_eval.py

eval-routing: ## Run routing evaluation (LangSmith)
	uv run python evals/run_routing_eval.py

# --- Utilities --------------------------------------------------------------

reset: ## Full reset: nuke DB, vector store, logs
	uv run python scripts/reset_env.py
