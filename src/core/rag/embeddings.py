"""Embeddings wrapper — model is a config value, not a hardcoded import.

Default: BAAI/bge-m3 (~2.3GB, downloads on first call)
Alternative: BAAI/bge-small-en-v1.5 (~130MB, faster for dev)

Change via .env:
    EMBEDDING_MODEL=BAAI/bge-small-en-v1.5

Usage:
    from core.rag.embeddings import get_embeddings

    embeddings = get_embeddings()
    vectors = embeddings.embed_documents(["Hello world"])
"""

from __future__ import annotations

import logging

from langchain_huggingface import HuggingFaceEmbeddings

from config.settings import settings

logger = logging.getLogger("core.rag")

# Singleton — one embedding model instance for the whole process
_embeddings: HuggingFaceEmbeddings | None = None


def get_embeddings() -> HuggingFaceEmbeddings:
    """Return the shared embedding model, creating it on first call.

    Downloads the model weights on first use (may take a few minutes
    for BGE-M3 at ~2.3GB). Subsequent calls return the cached instance.

    Model is determined by settings.embedding_model (reads from .env).
    """
    global _embeddings
    if _embeddings is None:
        logger.info(
            "Loading embedding model '%s' (this may download weights on first run)...",
            settings.embedding_model,
        )
        _embeddings = HuggingFaceEmbeddings(
            model_name=settings.embedding_model,
            model_kwargs={"device": "cpu"},
            encode_kwargs={
                "normalize_embeddings": True,  # Required for cosine similarity
                "batch_size": 32,
            },
        )
        logger.info("Embedding model loaded: %s", settings.embedding_model)

    return _embeddings
