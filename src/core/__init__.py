"""Enterprise AI Agent — core package.

This is the root package for all agent components:
    - db/          — SQLAlchemy models, session factory, migrations
    - mcp_server/  — FastMCP server (query tool + schema resource)
    - rag/         — Document loaders, chunking, embeddings, retriever
    - llm/         — LLM provider wrappers, router, prompt templates
    - guardrails/  — RBAC policy, auth, input/output middleware
    - graph/       — LangGraph state, nodes, orchestration
    - observability/ — LangSmith tracing setup
"""
