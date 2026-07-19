"""Chunking strategies — split Documents by doc_type.

EXPERIMENT RESULTS (notebooks/chunking_experiments.ipynb — 2026-07-19):
─────────────────────────────────────────────────────────────────────────
Strategy         Recall@5  Precision@5  MRR    Composite
header_aware     0.950     0.480        0.892  0.921  <- WINNER
recursive_small  0.950     0.430        0.883  0.917
recursive_large  0.950     0.320        0.875  0.912
recursive_medium 0.950     0.370        0.867  0.909
semantic         (lower — high cost, marginal gain on structured docs)
─────────────────────────────────────────────────────────────────────────

Conclusion: header_aware wins because our docs are well-structured markdown.
Splitting on H2/H3 headers first preserves section semantics, which means
the right chunk ranks higher (better MRR) and fewer irrelevant chunks are
returned (better Precision).

Strategy selection by doc_type:
    hr_policy         -> header_aware_policy   (self-contained policy sections)
    contract          -> header_aware_contract  (clause hierarchy maps to headers)
    contract_template -> header_aware_contract
    annual_report     -> header_aware_report   (financial sections header-delimited)
    department_report -> header_aware_report
    general / *       -> recursive_medium      (fallback for unstructured docs)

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
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

logger = logging.getLogger("core.rag")

# ── Header-aware split config ─────────────────────────────────────────────────
# Pass 1: split on markdown headers to preserve section semantics
_HEADERS_TO_SPLIT_ON = [
    ("#", "h1"),
    ("##", "h2"),
    ("###", "h3"),
    ("####", "h4"),
]

# Pass 2: secondary recursive split configs per doc type (experiment-validated)
StrategyName = Literal[
    "header_aware_policy",
    "header_aware_contract",
    "header_aware_report",
    "recursive_medium",
]

_SECONDARY_CONFIGS: dict[str, dict] = {
    # hr_policy: self-contained sections -> smaller secondary chunks, less overlap
    "header_aware_policy": {
        "chunk_size": 800,
        "chunk_overlap": 100,
        "separators": ["\n\n", "\n", " ", ""],
    },
    # contract: clause hierarchy -> medium chunks preserving full clause context
    "header_aware_contract": {
        "chunk_size": 1000,
        "chunk_overlap": 100,
        "separators": ["\n\n", "\n", " ", ""],
    },
    # report: narrative sections -> larger chunks to preserve financial context
    "header_aware_report": {
        "chunk_size": 1200,
        "chunk_overlap": 150,
        "separators": ["\n\n", "\n", " ", ""],
    },
    # fallback for docs without markdown header structure (e.g. raw .txt contracts)
    "recursive_medium": {
        "chunk_size": 1000,
        "chunk_overlap": 200,
        "separators": ["\n\n", "\n", " ", ""],
    },
}

# Mapping: doc_type -> secondary strategy name
_DOC_TYPE_TO_STRATEGY: dict[str, str] = {
    "hr_policy": "header_aware_policy",
    "contract": "header_aware_contract",
    "contract_template": "header_aware_contract",
    "annual_report": "header_aware_report",
    "department_report": "header_aware_report",
    "general": "recursive_medium",
}

# Header splitter is stateless — one shared instance
_HEADER_SPLITTER = MarkdownHeaderTextSplitter(
    headers_to_split_on=_HEADERS_TO_SPLIT_ON,
    strip_headers=False,  # Keep headers in chunk text for embedding context
)


def _get_strategy(doc_type: str) -> str:
    """Resolve a doc_type string to a secondary strategy name."""
    return _DOC_TYPE_TO_STRATEGY.get(doc_type, "recursive_medium")


def _build_secondary_splitter(strategy: str) -> RecursiveCharacterTextSplitter:
    """Build the secondary RecursiveCharacterTextSplitter for a strategy."""
    config = _SECONDARY_CONFIGS[strategy]
    return RecursiveCharacterTextSplitter(
        chunk_size=config["chunk_size"],
        chunk_overlap=config["chunk_overlap"],
        separators=config["separators"],
        length_function=len,
        is_separator_regex=False,
    )


def chunk_document(doc: Document) -> list[Document]:
    """Split a single Document using the validated header_aware two-pass strategy.

    Pass 1 (MarkdownHeaderTextSplitter):
        Split on H1/H2/H3/H4 markdown headers. Each section inherits the
        header path as metadata keys (h1, h2, h3, h4).

    Pass 2 (RecursiveCharacterTextSplitter):
        Split any section still too large using doc_type-tuned chunk sizes
        validated by the chunking experiment (MRR=0.892, Composite=0.921).

    Metadata preserved on every chunk:
        - All parent document metadata (doc_type, allowed_roles, etc.)
        - h1/h2/h3/h4 header path (from Pass 1, when present)
        - chunk_index   — zero-based position within the parent document
        - chunk_total   — total number of chunks from this parent
        - chunk_strategy — the secondary strategy applied

    Args:
        doc: A LangChain Document with normalised metadata.

    Returns:
        List of chunk Documents (at least 1).
    """
    doc_type = doc.metadata.get("doc_type", "general")
    strategy = _get_strategy(doc_type)

    # ── Pass 1: header split ──────────────────────────────────────────────────
    if strategy.startswith("header_aware"):
        try:
            header_splits = _HEADER_SPLITTER.split_text(doc.page_content)
            # Wrap back into Documents, merging parent metadata with header metadata
            header_docs = []
            for hs in header_splits:
                header_meta = hs.metadata if hasattr(hs, "metadata") else {}
                merged_meta = {**doc.metadata, **header_meta}
                header_docs.append(
                    Document(page_content=hs.page_content, metadata=merged_meta)
                )
        except Exception:
            # Graceful fallback: plain .txt contracts with numbered clauses not headers
            logger.debug(
                "Header split failed for '%s' — falling back to recursive pass only",
                doc.metadata.get("source_doc_id", "unknown"),
            )
            header_docs = [doc]
    else:
        header_docs = [doc]

    # ── Pass 2: secondary size-based split ────────────────────────────────────
    secondary_splitter = _build_secondary_splitter(strategy)
    chunks = secondary_splitter.split_documents(header_docs)

    # ── Annotate chunks ───────────────────────────────────────────────────────
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = i
        chunk.metadata["chunk_total"] = len(chunks)
        chunk.metadata["chunk_strategy"] = strategy

    logger.debug(
        "Chunked '%s' (%s) -> %d chunks (strategy=%s)",
        doc.metadata.get("source_doc_id", "unknown"),
        doc_type,
        len(chunks),
        strategy,
    )
    return chunks


def chunk_documents(docs: list[Document]) -> list[Document]:
    """Split a list of Documents into chunks using the validated header_aware strategy.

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

        strategy = (
            chunks[0].metadata.get("chunk_strategy", "recursive_medium")
            if chunks
            else "recursive_medium"
        )
        strategy_counts[strategy] = strategy_counts.get(strategy, 0) + len(chunks)

    logger.info(
        "Chunking complete: %d docs -> %d chunks | by strategy: %s",
        len(docs),
        len(all_chunks),
        strategy_counts,
    )
    return all_chunks
