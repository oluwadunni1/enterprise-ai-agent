"""Ingest documents into the vector store.

Orchestrates: loaders → chunking → embeddings → vector store upsert
for the entire data/documents/ tree (real + synthetic).

Usage:
    uv run python scripts/ingest_documents.py

Options (as env vars):
    VECTOR_STORE_BACKEND=chroma    (default) or pinecone
    EMBEDDING_MODEL=BAAI/bge-m3   (default)

What it does:
    1. Loads all supported files from data/documents/real/ and data/documents/synthetic/
    2. Chunks each document by doc_type strategy
    3. Embeds all chunks using the configured embedding model
    4. Upserts into the vector store (avoids re-embedding unchanged docs)
    5. Prints summary stats
"""

from __future__ import annotations

import logging
import sys
from collections import Counter
from pathlib import Path

from config.log_setup import setup_logging

# Initialise logging before any other imports that might log
setup_logging()
logger = logging.getLogger("core.rag")

from core.rag.chunking import chunk_documents
from core.rag.loaders import load_directory
from core.rag.vectorstore import get_vectorstore

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "data" / "documents"


def main() -> None:
    print("=" * 60)
    print("Document Ingestion Pipeline")
    print("=" * 60)

    # ── Step 1: Load ─────────────────────────────────────────────────────
    print("\n[1/4] Loading documents from data/documents/...")

    if not DOCS_DIR.exists():
        print(f"  ✗ Documents directory not found: {DOCS_DIR}")
        print("  Run: uv run python scripts/generate_synthetic_docs.py")
        sys.exit(1)

    all_docs = load_directory(DOCS_DIR, recursive=True)

    if not all_docs:
        print("  ✗ No documents found. Check data/documents/ has .md, .pdf, or .txt files.")
        sys.exit(1)

    # Print load summary
    doc_type_counts = Counter(d.metadata.get("doc_type", "unknown") for d in all_docs)
    synthetic_count = sum(1 for d in all_docs if d.metadata.get("synthetic"))
    real_count = len(all_docs) - synthetic_count

    print(f"  ✓ Loaded {len(all_docs)} documents")
    print(f"    Real:      {real_count}")
    print(f"    Synthetic: {synthetic_count}")
    print(f"    By type:   {dict(doc_type_counts)}")

    # ── Step 2: Chunk ─────────────────────────────────────────────────────
    print("\n[2/4] Chunking documents...")
    chunks = chunk_documents(all_docs)

    strategy_counts = Counter(c.metadata.get("chunk_strategy", "unknown") for c in chunks)
    avg_chunk_size = sum(len(c.page_content) for c in chunks) // len(chunks) if chunks else 0

    print(f"  ✓ {len(chunks)} chunks created from {len(all_docs)} documents")
    print(f"    By strategy: {dict(strategy_counts)}")
    print(f"    Avg chunk size: {avg_chunk_size} chars")

    # ── Step 3: Embed + Upsert ────────────────────────────────────────────
    print("\n[3/4] Embedding and upserting to vector store...")
    print("  (BGE-M3 will download ~2.3GB on first run — this is normal)")

    vs = get_vectorstore(force_new=True)

    # Batch upsert in groups of 100 to avoid memory issues
    batch_size = 100
    total_batches = (len(chunks) + batch_size - 1) // batch_size

    for i in range(0, len(chunks), batch_size):
        batch = chunks[i: i + batch_size]
        batch_num = i // batch_size + 1
        vs.add_documents(batch)
        print(f"  Batch {batch_num}/{total_batches}: {len(batch)} chunks embedded", end="\r")

    print(f"\n  ✓ {len(chunks)} chunks upserted to vector store")

    # ── Step 4: Quick smoke test ──────────────────────────────────────────
    print("\n[4/4] Smoke test — verifying retrieval...")

    test_queries = [
        ("What is the annual leave entitlement?", "junior_staff"),
        ("What are the payment terms for vendors?", "manager"),
        ("What was the revenue in 2025?", "compliance_officer"),
    ]

    for query, role in test_queries:
        from core.rag.retriever import get_retriever
        retriever = get_retriever(role=role, k=3)
        results = retriever.invoke(query)
        top_source = results[0].metadata.get("source_doc_id", "unknown") if results else "no results"
        print(f"  [{role}] '{query[:50]}...' → {len(results)} results, top: {top_source}")

    print(f"\n{'=' * 60}")
    print("✅ Ingestion complete!")
    print(f"{'=' * 60}")
    print(f"\n  Documents: {len(all_docs)}")
    print(f"  Chunks:    {len(chunks)}")
    print(f"  Backend:   {vs.__class__.__name__}")
    print(f"\n  Next steps:")
    print("    1. Build evals/datasets/rag_eval_set.jsonl")
    print("    2. Run: uv run python evals/run_retrieval_eval.py")


if __name__ == "__main__":
    main()
