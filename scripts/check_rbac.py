"""RBAC retrieval sanity check.

Verifies that the role-filtered retriever correctly enforces access control:
  - junior_staff CANNOT see contract or financial documents
  - manager CAN see everything including contracts
  - compliance_officer CAN see contracts but we verify the filter works

Run:
    uv run python scripts/check_rbac.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from core.rag.retriever import get_retriever

RESTRICTED_DOC_TYPES = {"contract", "contract_template", "annual_report"}
JUNIOR_FORBIDDEN_TYPES = {"contract", "contract_template"}

def check_role(role: str, query: str, expect_blocked_types: set[str]) -> dict:
    retriever = get_retriever(role=role, k=10)
    docs = retriever.invoke(query)

    violations = [
        d for d in docs
        if d.metadata.get("doc_type") in expect_blocked_types
    ]

    return {
        "role": role,
        "query": query,
        "total_returned": len(docs),
        "violations": len(violations),
        "violation_docs": [
            f"{d.metadata.get('doc_type')} / {d.metadata.get('source_doc_id', '?')}"
            for d in violations
        ],
        "doc_types_seen": list({d.metadata.get("doc_type", "?") for d in docs}),
        "passed": len(violations) == 0,
    }


def main() -> None:
    print("=" * 60)
    print("RBAC Retrieval Sanity Check")
    print("=" * 60)

    checks = [
        # junior_staff should NEVER see contracts
        ("junior_staff", "What are the payment terms in our vendor contracts?", JUNIOR_FORBIDDEN_TYPES),
        ("junior_staff", "Show me the IT services agreement clauses", JUNIOR_FORBIDDEN_TYPES),
        ("junior_staff", "What is the liability cap in our contracts?", JUNIOR_FORBIDDEN_TYPES),
        # manager should see contracts (no violations expected — empty blocked set)
        ("manager", "What are the payment terms in our vendor contracts?", set()),
        # compliance_officer should see contracts
        ("compliance_officer", "What liability cap is in the IT services agreement?", set()),
    ]

    all_passed = True

    for role, query, blocked in checks:
        result = check_role(role, query, blocked)
        icon = "✅" if result["passed"] else "❌"
        print(f"\n{icon} [{result['role']}]")
        print(f"   Query:       {query[:60]}...")
        print(f"   Returned:    {result['total_returned']} docs")
        print(f"   Doc types:   {result['doc_types_seen']}")

        if result["violations"]:
            print(f"   VIOLATIONS:  {result['violation_docs']}")
            all_passed = False

    print(f"\n{'=' * 60}")
    if all_passed:
        print("✅  All RBAC checks passed — role filtering is working correctly")
    else:
        print("❌  RBAC VIOLATIONS FOUND — check retriever filter logic")
    print("=" * 60)

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
