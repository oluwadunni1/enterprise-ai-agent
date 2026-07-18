"""Centralized settings — every module imports from here.

Uses pydantic-settings to read environment variables from .env.
Nothing else in the codebase should read os.environ directly.

Usage:
    from config.settings import settings

    print(settings.database_url)
    print(settings.hf_token)
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application-wide configuration, loaded from environment variables / .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # ------------------------------------------------------------------ #
    # LLM Providers
    # ------------------------------------------------------------------ #
    hf_token: str = ""

    # ------------------------------------------------------------------ #
    # LangSmith Observability
    # ------------------------------------------------------------------ #
    langsmith_api_key: str = ""
    langsmith_project: str = "enterprise-ai-agent"
    langchain_tracing_v2: str = "true"

    # ------------------------------------------------------------------ #
    # Database
    # ------------------------------------------------------------------ #
    database_url: str = (
        "postgresql+psycopg2://postgres:postgres@localhost:5432/enterprise_agent"
    )

    # ------------------------------------------------------------------ #
    # Vector Store
    # ------------------------------------------------------------------ #
    vector_store_backend: str = "chroma"  # "chroma" | "pinecone"
    chroma_persist_dir: str = "./data/vectorstore/chroma"
    pinecone_api_key: str = ""
    pinecone_index_name: str = "enterprise-agent"

    # ------------------------------------------------------------------ #
    # Embeddings
    # ------------------------------------------------------------------ #
    embedding_model: str = "BAAI/bge-m3"

    # ------------------------------------------------------------------ #
    # LLM Models
    # ------------------------------------------------------------------ #
    routing_model: str = "Qwen/Qwen3-8B"
    sql_model: str = "defog/sqlcoder-70b-alpha"
    generalist_model: str = "Qwen/Qwen3-235B-A22B"
    fallback_model: str = "meta-llama/Llama-3.1-8B-Instruct"

    # ------------------------------------------------------------------ #
    # Application
    # ------------------------------------------------------------------ #
    log_level: str = "INFO"
    app_env: str = "development"  # development | staging | production


# Singleton — import this, not the class.
settings = Settings()
