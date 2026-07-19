"""Vector store factory — one interface, two backends.

Backend is selected by VECTOR_STORE_BACKEND in .env:
    "chroma"   → Chroma (local, zero setup, default)
    "pinecone" → PineconeVectorStore (managed cloud, optional)

Nothing outside this module imports chromadb or pinecone directly.

Usage:
    from core.rag.vectorstore import get_vectorstore

    # Get or create the vector store
    vs = get_vectorstore()

    # Add documents
    vs.add_documents(chunks)

    # Search
    results = vs.similarity_search("overtime policy", k=5)

    # Search with metadata filter
    results = vs.similarity_search(
        "overtime policy",
        k=5,
        filter={"department": "HR"},
    )
"""

from __future__ import annotations

import logging
from pathlib import Path

from langchain_core.vectorstores import VectorStore

from config.settings import settings
from core.rag.embeddings import get_embeddings

logger = logging.getLogger("core.rag")

# Singleton
_vectorstore: VectorStore | None = None


def get_vectorstore(force_new: bool = False) -> VectorStore:
    """Return the configured vector store, creating it on first call.

    Args:
        force_new: If True, create a fresh instance even if one exists.
                   Useful for the ingest script (avoid stale singleton).

    Returns:
        A LangChain VectorStore instance (Chroma or Pinecone).
    """
    global _vectorstore
    if _vectorstore is not None and not force_new:
        return _vectorstore

    backend = settings.vector_store_backend.lower()

    if backend == "chroma":
        _vectorstore = _build_chroma()
    elif backend == "pinecone":
        _vectorstore = _build_pinecone()
    else:
        raise ValueError(
            f"Unknown VECTOR_STORE_BACKEND='{backend}'. "
            "Must be 'chroma' or 'pinecone'."
        )

    return _vectorstore


def _build_chroma() -> VectorStore:
    """Build a Chroma vector store with local persistence."""
    from langchain_chroma import Chroma

    persist_dir = Path(settings.chroma_persist_dir)
    persist_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Using Chroma vector store at '%s'", persist_dir)

    return Chroma(
        collection_name="enterprise_agent_docs",
        embedding_function=get_embeddings(),
        persist_directory=str(persist_dir),
    )


def _build_pinecone() -> VectorStore:
    """Build a Pinecone vector store (managed cloud)."""
    try:
        from langchain_pinecone import PineconeVectorStore
    except ImportError:
        raise ImportError(
            "langchain-pinecone is not installed. "
            "Run: uv add 'langchain-pinecone' or set VECTOR_STORE_BACKEND=chroma"
        )

    if not settings.pinecone_api_key:
        raise ValueError(
            "PINECONE_API_KEY is not set in .env. "
            "Set it or use VECTOR_STORE_BACKEND=chroma."
        )

    logger.info("Using Pinecone vector store (index='%s')", settings.pinecone_index_name)

    return PineconeVectorStore(
        index_name=settings.pinecone_index_name,
        embedding=get_embeddings(),
    )
