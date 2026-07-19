"""Chunking strategies — split Documents by doc_type.

Three strategies are defined but all use RecursiveCharacterTextSplitter
as a baseline first pass. The notebook (01_chunking_experiments.ipynb)
is where we compare against smarter strategies — no point optimising
chunking before the pipeline works end-to-end.

Strategy selection is by doc_type metadata:
    hr_policy         → policy strategy   (smaller chunks, less overlap — sections are self-contained)
    contract          → contract strategy (medium chunks, clause-aware separators)
    contract_template → contract strategy
    annual_report     → report strategy   (larger chunks, more overlap — narrative context matters)
    department_report → report strategy
    general / *       → default strategy

Usage:
    from core.rag.chunking import chunk_documents
    from core.rag.loaders import load_directory

    docs = load_directory(Path("data/documents"))
    chunks = chunk_documents(docs)
"""

from __future__ import annotations

import logging
from typing import Literal

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger("core.rag")

# ── Strategy configs ─────────────────────────────────────────────────────────

StrategyName = Literal["policy", "contract", "report", "default"]

_STRATEGY_CONFIGS: dict[StrategyName, dict] = {
    "policy": {
        # HR policy sections are self-contained; smaller chunks reduce hallucination risk
        "chunk_size": 800,
        "chunk_overlap": 100,
        "separators": ["\n## ", "\n### ", "\n#### ", "\n\n", "\n", " ", ""],
    },
    "contract": {
        # Clause-level splitting for contracts; clauses average 200-600 words
        "chunk_size": 1200,
        "chunk_overlap": 150,
        "separators": [
            "\n## ",
            "\n### ",
            "\n#### ",
            "\n\n",
            r"\n\d+\.\d+",   # Numbered sub-clauses like "3.2"
            r"\n\d+\.",      # Numbered clauses like "3."
            "\n",
            " ",
            "",
        ],
    },
    "report": {
        # Annual/department reports are narrative; preserve context with larger chunks
        "chunk_size": 1500,
        "chunk_overlap": 300,
        "separators": ["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    },
    "default": {
        "chunk_size": 1000,
        "chunk_overlap": 200,
        "separators": ["\n\n", "\n", " ", ""],
    },
}

# Mapping from doc_type string → strategy name
_DOC_TYPE_TO_STRATEGY: dict[str, StrategyName] = {
    "hr_policy": "policy",
    "contract": "contract",
    "contract_template": "contract",
    "annual_report": "report",
    "department_report": "report",
    "general": "default",
}


def _get_strategy(doc_type: str) -> StrategyName:
    """Resolve a doc_type string to a strategy name."""
    return _DOC_TYPE_TO_STRATEGY.get(doc_type, "default")


def _build_splitter(strategy: StrategyName) -> RecursiveCharacterTextSplitter:
    """Build a RecursiveCharacterTextSplitter for the given strategy."""
    config = _STRATEGY_CONFIGS[strategy]
    return RecursiveCharacterTextSplitter(
        chunk_size=config["chunk_size"],
        chunk_overlap=config["chunk_overlap"],
        separators=config["separators"],
        length_function=len,
        is_separator_regex=False,
    )


def chunk_document(doc: Document) -> list[Document]:
    """Split a single Document into chunks using the appropriate strategy.

    The parent document's metadata is preserved on every chunk, with
    two additions:
        chunk_index  — zero-based position within the parent document
        chunk_total  — total number of chunks from this parent

    Args:
        doc: A LangChain Document with normalised metadata.

    Returns:
        List of chunk Documents (at least 1).
    """
    doc_type = doc.metadata.get("doc_type", "general")
    strategy = _get_strategy(doc_type)
    splitter = _build_splitter(strategy)

    chunks = splitter.split_documents([doc])

    # Annotate chunks with their position
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = i
        chunk.metadata["chunk_total"] = len(chunks)
        chunk.metadata["chunk_strategy"] = strategy

    logger.debug(
        "Chunked '%s' (%s) → %d chunks (strategy=%s)",
        doc.metadata.get("source_doc_id", "unknown"),
        doc_type,
        len(chunks),
        strategy,
    )
    return chunks


def chunk_documents(docs: list[Document]) -> list[Document]:
    """Split a list of Documents into chunks.

    Args:
        docs: Documents loaded by loaders.py (with normalised metadata).

    Returns:
        Flat list of all chunks across all documents.
    """
    all_chunks: list[Document] = []
    strategy_counts: dict[str, int] = {}

    for doc in docs:
        chunks = chunk_document(doc)
        all_chunks.extend(chunks)

        strategy = chunks[0].metadata.get("chunk_strategy", "default") if chunks else "default"
        strategy_counts[strategy] = strategy_counts.get(strategy, 0) + len(chunks)

    logger.info(
        "Chunking complete: %d docs → %d chunks | by strategy: %s",
        len(docs),
        len(all_chunks),
        strategy_counts,
    )
    return all_chunks
