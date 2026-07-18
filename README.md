# Enterprise AI Agent

> SQL + RAG Assistant with RBAC Guardrails — built on LangGraph, observed with LangSmith

An intelligent agent for a hypothetical mid-size organization that answers questions requiring **structured data** (Postgres via MCP), **unstructured knowledge** (HR policies, contracts, reports via RAG), or both — with real code-level RBAC enforcement, not prompt-based trust.

## Architecture

```
                 User query + resolved role
                             │
                             ▼
                    LangGraph router node
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
          SQL branch     RAG branch     both → merge
              │              │          in report_node
              ▼              ▼
     schema resource    retriever (role-
     (MCP, role-        filtered) → vector
     filtered) + SQL-   store → generalist
     specialist LLM     LLM synthesis
              │              │
              ▼              │
     sql_guard (sqlglot,     │
     RBAC allow-list)        │
              │              │
              ▼              │
     MCP tool → Postgres     │
     (read-only, RLS)        │
              │              │
              └──────┬───────┘
                     ▼
        Output guardrail middleware
                     │
                     ▼
                Final answer
       (LangSmith traces every hop)
```

## Tech Stack

| Layer | Technology |
|---|---|
| Orchestration | LangGraph (StateGraph, conditional edges) |
| LLM Providers | HuggingFace Inference Providers via `langchain-huggingface` |
| RAG | `langchain-chroma` / `langchain-pinecone`, BGE-M3 embeddings |
| Database | Postgres 16 + SQLAlchemy 2.0 + Alembic |
| MCP Server | FastMCP (stdio transport) |
| MCP Client | `langchain-mcp-adapters` |
| SQL Guardrails | `sqlglot` parsing + RBAC allowlist |
| PII Detection | Presidio |
| Observability | LangSmith |
| Config | `pydantic-settings` |

## Quick Start

### Prerequisites
- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- Docker Desktop (for Postgres)

### Setup

```bash
# 1. Clone and enter the project
git clone <repo-url>
cd enterprise-ai-agent

# 2. Copy environment template and fill in your API keys
cp .env.example .env

# 3. Install dependencies
uv sync

# 4. Start Postgres
docker compose up -d

# 5. Verify
uv run python -c "from config.settings import settings; print(f'Settings loaded: {settings.app_env}')"
```

### Common Commands

```bash
uv sync                    # Install/sync dependencies
docker compose up -d       # Start Postgres
docker compose down -v     # Reset Postgres (nuke volume)
uv run pytest tests/ -v    # Run tests
uv run ruff check .        # Lint
uv run ruff format .       # Format
```

## Project Structure

```
enterprise-ai-agent/
├── config/                     # Settings, RBAC policy, logging
│   ├── settings.py             # pydantic-settings (reads .env)
│   ├── roles_permissions.yaml  # RBAC policy — single source of truth
│   └── logging.yaml            # Structured logging config
├── data/
│   ├── documents/              # Real + synthetic docs for RAG
│   └── db_seed/                # Database seed fixtures
├── scripts/                    # Data generation & ingestion
├── src/core/
│   ├── db/                     # SQLAlchemy models, sessions, migrations
│   ├── mcp_server/             # FastMCP server + client
│   ├── rag/                    # Loaders, chunking, embeddings, retriever
│   ├── llm/                    # Provider wrappers, router, prompts
│   ├── guardrails/             # Auth, policy, input/output middleware
│   ├── graph/                  # LangGraph state, nodes, orchestration
│   └── observability/          # LangSmith tracing
├── evals/                      # LangSmith evaluation datasets + runners
├── tests/                      # Unit + integration tests
└── notebooks/                  # Experimentation notebooks
```

## Build Phases

| Phase | Focus | Status |
|---|---|---|
| 0 | Environment & Config | ✅ |
| 1 | Synthetic Company & Database | ⬜ |
| 2 | Document Corpus & RAG Ingestion | ⬜ |
| 3 | MCP Server (Query Tool + Schema Resource) | ⬜ |
| 4 | Guardrails & RBAC | ⬜ |
| 5 | LLM Provider Layer | ⬜ |
| 6 | LangGraph Orchestration | ⬜ |
| 7 | Testing & Evaluation | ⬜ |

## License

MIT
