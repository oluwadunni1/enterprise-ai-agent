# %% [markdown]
# # Chunking Strategy Experiments
# ## Enterprise AI Agent — `notebooks/chunking.ipynb`
#
# **Goal:** Compare 5 chunking strategies across 3 document types
# and pick the best one using real retrieval metrics (Recall@k, MRR, Precision@k).
#
# **Strategies tested:**
# 1. `recursive_small`   — RecursiveCharacterTextSplitter (chunk=500, overlap=50)
# 2. `recursive_medium`  — RecursiveCharacterTextSplitter (chunk=1000, overlap=200) ← current baseline
# 3. `recursive_large`   — RecursiveCharacterTextSplitter (chunk=1500, overlap=300)
# 4. `header_aware`      — MarkdownHeaderTextSplitter → RecursiveCharacterTextSplitter
# 5. `semantic`          — SemanticChunker (BGE-M3 sentence boundaries)
#
# **Evaluation:** Each strategy gets its own in-memory Chroma collection.
# We run 20 gold questions and compute Recall@k, Precision@k, and MRR.

# %% [markdown]
# ## Cell 1 — Imports & Setup

# %%
import sys
import os
from pathlib import Path

# Add project root to sys.path so we can import from src/core and config
PROJECT_ROOT = Path().resolve().parent  # notebooks/ is one level down from root
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import json
import textwrap
from collections import defaultdict

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from IPython.display import display

# LangChain
from langchain_core.documents import Document
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    MarkdownHeaderTextSplitter,
)
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_experimental.text_splitter import SemanticChunker

# Project modules
from config.settings import settings
from core.rag.loaders import load_directory

print(f"Project root: {PROJECT_ROOT}")
print(f"Embedding model: {settings.embedding_model}")
print("Imports OK ✓")


# %% [markdown]
# ## Cell 2 — Load & inspect the document corpus

# %%
DOCS_DIR = PROJECT_ROOT / "data" / "documents"

docs = load_directory(DOCS_DIR, recursive=True)
print(f"Loaded {len(docs)} documents\n")

# Distribution by doc_type
from collections import Counter
type_counts = Counter(d.metadata["doc_type"] for d in docs)
for t, c in type_counts.items():
    print(f"  {t:25s}: {c} doc(s)")

print(f"\nSample metadata:")
print(json.dumps(docs[0].metadata, indent=2))
print(f"\nSample content (first 300 chars):")
print(docs[0].page_content[:300])


# %% [markdown]
# ## Cell 3 — Load the shared embedding model (runs once)

# %%
print(f"Loading embedding model: {settings.embedding_model}")
print("(First run downloads ~2.3GB for BGE-M3 — already done if you've run ingest_documents.py)")

embeddings = HuggingFaceEmbeddings(
    model_name=settings.embedding_model,
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True, "batch_size": 32},
)

# Quick sanity check
test_vec = embeddings.embed_query("test")
print(f"Embedding dimension: {len(test_vec)} ✓")


# %% [markdown]
# ## Cell 4 — Define the 5 chunking strategies

# %%
def strategy_recursive_small(docs: list[Document]) -> list[Document]:
    """Small chunks, minimal overlap — good for precise fact retrieval."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    )
    return splitter.split_documents(docs)


def strategy_recursive_medium(docs: list[Document]) -> list[Document]:
    """Medium chunks — current production baseline."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    )
    return splitter.split_documents(docs)


def strategy_recursive_large(docs: list[Document]) -> list[Document]:
    """Large chunks — preserves more narrative context."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1500,
        chunk_overlap=300,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    )
    return splitter.split_documents(docs)


def strategy_header_aware(docs: list[Document]) -> list[Document]:
    """Split on markdown headers first, then recursively.
    Best for documents with clear section structure (HR policies, reports).
    """
    headers_to_split_on = [
        ("#", "h1"),
        ("##", "h2"),
        ("###", "h3"),
        ("####", "h4"),
    ]
    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=False,  # Keep headers in chunk text for context
    )
    secondary_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        separators=["\n\n", "\n", " ", ""],
    )

    all_chunks = []
    for doc in docs:
        # Step 1: split by headers
        header_chunks = header_splitter.split_text(doc.page_content)
        # Step 2: wrap back into Documents with parent metadata
        for hc in header_chunks:
            child_doc = Document(
                page_content=hc.page_content,
                metadata={**doc.metadata, **hc.metadata},  # Merge header keys
            )
            all_chunks.append(child_doc)

    # Step 3: secondary split if any chunk is still too large
    final_chunks = secondary_splitter.split_documents(all_chunks)
    return final_chunks


def strategy_semantic(docs: list[Document]) -> list[Document]:
    """Semantic chunker — splits at sentence boundaries where meaning shifts.
    Uses embedding similarity to detect semantic breakpoints.
    Requires langchain-experimental.
    """
    chunker = SemanticChunker(
        embeddings,
        breakpoint_threshold_type="percentile",
        breakpoint_threshold_amount=85,  # Split when similarity drops below 85th percentile
    )
    return chunker.split_documents(docs)


STRATEGIES = {
    "recursive_small":  strategy_recursive_small,
    "recursive_medium": strategy_recursive_medium,
    "recursive_large":  strategy_recursive_large,
    "header_aware":     strategy_header_aware,
    "semantic":         strategy_semantic,
}

# Preview chunk counts for each strategy (without embedding yet)
print(f"{'Strategy':<20} {'Chunks':>8} {'Avg Chars':>10} {'Min':>6} {'Max':>6}")
print("-" * 55)
for name, fn in STRATEGIES.items():
    chunks = fn(docs)
    sizes = [len(c.page_content) for c in chunks]
    print(
        f"{name:<20} {len(chunks):>8} "
        f"{int(np.mean(sizes)):>10} "
        f"{min(sizes):>6} "
        f"{max(sizes):>6}"
    )


# %% [markdown]
# ## Cell 5 — Ground Truth Questions
#
# 20 hand-written Q&A pairs with the expected source document.
# These are written against the known content of our synthetic docs
# so the expected answer is deterministic.
#
# Format: (question, expected_source_doc_id, answer_excerpt)

# %%
GROUND_TRUTH = [
    # --- HR Policy: Annual Leave ---
    (
        "How many days of annual leave are employees entitled to?",
        "hr_policy_annual_leave",
        "25 days",
    ),
    (
        "How many unused leave days can be carried over to the next year?",
        "hr_policy_annual_leave",
        "5 unused leave days",
    ),
    (
        "How far in advance must employees submit a leave request for 4 or more days?",
        "hr_policy_annual_leave",
        "10 working days",
    ),
    (
        "What happens to unused annual leave days beyond the carry-over limit?",
        "hr_policy_annual_leave",
        "forfeited",
    ),
    # --- HR Policy: Overtime ---
    (
        "What is the maximum number of overtime hours allowed per week?",
        "hr_policy_overtime",
        "10 additional hours",
    ),
    (
        "What overtime compensation do junior and senior employees receive?",
        "hr_policy_overtime",
        "TOIL at a 1.5:1 ratio",
    ),
    (
        "Do managers and directors get overtime pay at Aegis?",
        "hr_policy_overtime",
        "not eligible for overtime pay",
    ),
    # --- HR Policy: Expenses ---
    (
        "What is the expense approval threshold that requires Department Head approval?",
        "hr_policy_expenses",
        "500",
    ),
    (
        "What is the maximum nightly accommodation reimbursement in London?",
        "hr_policy_expenses",
        "£150",
    ),
    (
        "Within how many days must expense claims be submitted?",
        "hr_policy_expenses",
        "30 days",
    ),
    # --- Procurement Policy ---
    (
        "What is the maximum purchase order value a junior employee can raise?",
        "hr_policy_procurement",
        "5,000",
    ),
    (
        "How many days notice is required before a contract expires for renewal?",
        "hr_policy_procurement",
        "90 days",
    ),
    (
        "What are the standard vendor payment terms at Aegis?",
        "hr_policy_procurement",
        "30 days",
    ),
    # --- Annual Report 2025 ---
    (
        "What was Aegis Procurement Solutions total revenue in 2025?",
        "annual_report_2025",
        "24,100,000",
    ),
    (
        "How many procurement contracts were awarded in 2025?",
        "annual_report_2025",
        "156",
    ),
    # --- Annual Report 2024 ---
    (
        "What was the total payroll expenditure in 2024?",
        "annual_report_2024",
        "8,200,000",
    ),
    # --- Department Reports ---
    (
        "How many purchase orders were raised by the procurement department in Q4 2025?",
        "dept_report_procurement_q4_2025",
        "247",
    ),
    (
        "What was the average PO processing time in Q4 2025?",
        "dept_report_procurement_q4_2025",
        "3.2 days",
    ),
    (
        "How many employees completed their probationary period in Q4 2025?",
        "dept_report_hr_q4_2025",
        "9 employees",
    ),
    (
        "What percentage of employees received a Meets Expectations or above rating?",
        "dept_report_hr_q4_2025",
        "87%",
    ),
]

print(f"Ground truth: {len(GROUND_TRUTH)} questions")
for i, (q, src, ans) in enumerate(GROUND_TRUTH[:3], 1):
    print(f"\n  Q{i}: {q}")
    print(f"      Expected source: {src}")
    print(f"      Expected answer: {ans}")


# %% [markdown]
# ## Cell 6 — Build in-memory Chroma collections per strategy
#
# ⚠️ This cell embeds all chunks for every strategy — it will take
# several minutes depending on your machine. Each strategy creates
# its own isolated in-memory collection so they don't interfere.

# %%
from chromadb import Client
from chromadb.config import Settings as ChromaSettings

VECTORSTORES: dict[str, Chroma] = {}

for strategy_name, strategy_fn in STRATEGIES.items():
    print(f"Building: {strategy_name}...", end=" ")
    
    chunks = strategy_fn(docs)
    
    vs = Chroma(
        collection_name=f"exp_{strategy_name}",
        embedding_function=embeddings,
        # In-memory (no persist_directory) — temporary for experiments
    )
    vs.add_documents(chunks)
    VECTORSTORES[strategy_name] = vs
    
    sizes = [len(c.page_content) for c in chunks]
    print(f"✓ {len(chunks)} chunks (avg {int(np.mean(sizes))} chars)")

print("\nAll vector stores built ✓")


# %% [markdown]
# ## Cell 7 — Retrieval Evaluation
#
# For each strategy, run all 20 questions and compute:
# - **Recall@k** — was the correct source in the top k results?
# - **Precision@k** — of the k returned results, how many were relevant?
# - **MRR** — Mean Reciprocal Rank (1/rank of first correct result)
#
# "Correct" = the retrieved chunk's `source_doc_id` matches the expected source.

# %%
def evaluate_strategy(
    vs: Chroma,
    ground_truth: list[tuple],
    k: int = 5,
) -> dict:
    """Run all ground truth queries and compute retrieval metrics."""
    recall_hits = []
    precision_hits = []
    reciprocal_ranks = []
    per_question_results = []

    for query, expected_source, expected_answer in ground_truth:
        results = vs.similarity_search(query, k=k)
        retrieved_sources = [r.metadata.get("source_doc_id", "") for r in results]

        # Recall@k — did any of the top k contain the right source?
        hit = any(expected_source in src for src in retrieved_sources)
        recall_hits.append(int(hit))

        # Precision@k — what fraction of top k were relevant?
        relevant_count = sum(1 for src in retrieved_sources if expected_source in src)
        precision_hits.append(relevant_count / k)

        # MRR — reciprocal rank of first correct result
        rr = 0.0
        for rank, src in enumerate(retrieved_sources, 1):
            if expected_source in src:
                rr = 1.0 / rank
                break
        reciprocal_ranks.append(rr)

        per_question_results.append({
            "query": query[:60] + "..." if len(query) > 60 else query,
            "expected_source": expected_source,
            "top_result": retrieved_sources[0] if retrieved_sources else "none",
            "hit": hit,
            "rr": rr,
        })

    return {
        f"recall@{k}": np.mean(recall_hits),
        f"precision@{k}": np.mean(precision_hits),
        "mrr": np.mean(reciprocal_ranks),
        "per_question": per_question_results,
    }


# Run evaluation for all strategies
K = 5  # Top-k to evaluate
RESULTS: dict[str, dict] = {}

print(f"Evaluating {len(STRATEGIES)} strategies × {len(GROUND_TRUTH)} questions (k={K})...\n")
print(f"{'Strategy':<20} {'Recall@5':>10} {'Precision@5':>13} {'MRR':>8}")
print("-" * 55)

for strategy_name, vs in VECTORSTORES.items():
    metrics = evaluate_strategy(vs, GROUND_TRUTH, k=K)
    RESULTS[strategy_name] = metrics
    print(
        f"{strategy_name:<20} "
        f"{metrics[f'recall@{K}']:>10.3f} "
        f"{metrics[f'precision@{K}']:>13.3f} "
        f"{metrics['mrr']:>8.3f}"
    )


# %% [markdown]
# ## Cell 8 — Visualise Results

# %%
# Build summary DataFrame
summary_rows = []
for strategy, metrics in RESULTS.items():
    summary_rows.append({
        "Strategy": strategy,
        f"Recall@{K}": metrics[f"recall@{K}"],
        f"Precision@{K}": metrics[f"precision@{K}"],
        "MRR": metrics["mrr"],
    })

df = pd.DataFrame(summary_rows).set_index("Strategy")
df_sorted = df.sort_values("MRR", ascending=False)

print("=== Ranked Results (by MRR) ===")
display(df_sorted.style.format("{:.3f}").highlight_max(axis=0, color="#d4edda"))

# Bar chart
fig, axes = plt.subplots(1, 3, figsize=(15, 5))
fig.suptitle("Chunking Strategy Comparison — Enterprise AI Agent", fontsize=14, fontweight="bold")

metrics_to_plot = [f"Recall@{K}", f"Precision@{K}", "MRR"]
colors = ["#4C72B0", "#55A868", "#C44E52"]

for ax, metric, color in zip(axes, metrics_to_plot, colors):
    values = df_sorted[metric]
    bars = ax.barh(values.index[::-1], values.values[::-1], color=color, alpha=0.8)
    ax.set_xlabel(metric, fontsize=11)
    ax.set_xlim(0, 1.05)
    ax.axvline(x=0.7, color="gray", linestyle="--", alpha=0.5, label="0.7 threshold")
    ax.bar_label(bars, fmt="%.3f", padding=3, fontsize=9)
    ax.set_title(metric, fontsize=12)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)

plt.tight_layout()
plt.savefig(PROJECT_ROOT / "notebooks" / "chunking_comparison.png", dpi=150, bbox_inches="tight")
plt.show()
print("Chart saved to notebooks/chunking_comparison.png")


# %% [markdown]
# ## Cell 9 — Per-Question Breakdown
#
# Identify which questions are hardest for the best-performing strategy.

# %%
# Find the best strategy by MRR
best_strategy = max(RESULTS, key=lambda s: RESULTS[s]["mrr"])
print(f"Best strategy: {best_strategy} (MRR={RESULTS[best_strategy]['mrr']:.3f})\n")

per_q = RESULTS[best_strategy]["per_question"]
per_q_df = pd.DataFrame(per_q)

print("=== Misses (questions the best strategy got wrong) ===")
misses = per_q_df[~per_q_df["hit"]]
if misses.empty:
    print("  Perfect retrieval — no misses!")
else:
    for _, row in misses.iterrows():
        print(f"\n  ✗ Q: {row['query']}")
        print(f"    Expected: {row['expected_source']}")
        print(f"    Got:      {row['top_result']}")

print(f"\n=== Hits ({per_q_df['hit'].sum()}/{len(per_q_df)}) ===")
for _, row in per_q_df[per_q_df["hit"]].head(5).iterrows():
    print(f"  ✓ Q: {row['query']}")
    print(f"    RR={row['rr']:.3f}  Top result: {row['top_result']}")


# %% [markdown]
# ## Cell 10 — Also evaluate Recall@1 and Recall@3

# %%
print(f"{'Strategy':<20} {'R@1':>6} {'R@3':>6} {'R@5':>6} {'MRR':>8}")
print("-" * 45)

for strategy_name, vs in VECTORSTORES.items():
    r1 = evaluate_strategy(vs, GROUND_TRUTH, k=1)["recall@1"]
    r3 = evaluate_strategy(vs, GROUND_TRUTH, k=3)["recall@3"]
    r5 = RESULTS[strategy_name]["recall@5"]
    mrr = RESULTS[strategy_name]["mrr"]
    print(f"{strategy_name:<20} {r1:>6.3f} {r3:>6.3f} {r5:>6.3f} {mrr:>8.3f}")


# %% [markdown]
# ## Cell 11 — Chunk Size Distribution Analysis

# %%
fig, axes = plt.subplots(1, len(STRATEGIES), figsize=(18, 4), sharey=False)
fig.suptitle("Chunk Size Distribution by Strategy", fontsize=13, fontweight="bold")

for ax, (strategy_name, strategy_fn) in zip(axes, STRATEGIES.items()):
    chunks = strategy_fn(docs)
    sizes = [len(c.page_content) for c in chunks]
    
    ax.hist(sizes, bins=30, color="#4C72B0", alpha=0.75, edgecolor="white")
    ax.axvline(np.mean(sizes), color="red", linestyle="--", label=f"Mean={int(np.mean(sizes))}")
    ax.set_title(f"{strategy_name}\n(n={len(chunks)})", fontsize=9)
    ax.set_xlabel("Chars", fontsize=8)
    ax.legend(fontsize=7)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)

plt.tight_layout()
plt.savefig(PROJECT_ROOT / "notebooks" / "chunk_size_distributions.png", dpi=150, bbox_inches="tight")
plt.show()


# %% [markdown]
# ## Cell 12 — Decision & Recommendation
#
# Update `chunking.py` with the winning strategy for each doc_type.

# %%
print("=" * 60)
print("EXPERIMENT SUMMARY")
print("=" * 60)

# Rank by composite score (equal weight to Recall and MRR)
for name, metrics in sorted(RESULTS.items(), key=lambda x: x[1]["mrr"], reverse=True):
    composite = (metrics[f"recall@{K}"] + metrics["mrr"]) / 2
    print(f"\n  Strategy:    {name}")
    print(f"  Recall@5:    {metrics[f'recall@{K}']:.3f}")
    print(f"  Precision@5: {metrics[f'precision@{K}']:.3f}")
    print(f"  MRR:         {metrics['mrr']:.3f}")
    print(f"  Composite:   {composite:.3f}")

winner = max(RESULTS, key=lambda s: (RESULTS[s]["mrr"] + RESULTS[s][f"recall@{K}"]) / 2)
print(f"\n{'=' * 60}")
print(f"  WINNER: {winner}")
print(f"{'=' * 60}")
print(f"\nNext steps:")
print(f"  1. Update config in src/core/rag/chunking.py with '{winner}' settings")
print(f"  2. Re-run: uv run python scripts/ingest_documents.py")
print(f"  3. Run: uv run python evals/run_retrieval_eval.py for official baseline")
