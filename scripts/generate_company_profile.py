"""Generate the company profile — the single source of truth.

Writes data/company_profile.json. Every other generator script
and document-generation prompt reads from this file. This is
deterministic (no LLM, no randomness) — the same script always
produces the same output.

Usage:
    uv run python scripts/generate_company_profile.py
"""

from __future__ import annotations

import json
from pathlib import Path

# Project root (scripts/ is one level down)
ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "data" / "company_profile.json"


def generate_profile() -> dict:
    """Build the canonical company profile dictionary.

    This is the 'company bible' — every field here is referenced
    by the database seeder, the document generators, and the
    evaluation datasets. If you change something here, the entire
    downstream pipeline stays consistent automatically.
    """
    return {
        "company": {
            "name": "Aegis Procurement Solutions",
            "legal_name": "Aegis Procurement Solutions Ltd.",
            "industry": "Procurement & Supply Chain Consulting",
            "founded": 2019,
            "headquarters": "London, UK",
            "total_employees": 147,
            "description": (
                "Aegis Procurement Solutions is a mid-size procurement consultancy "
                "specialising in strategic sourcing, vendor management, and supply chain "
                "optimisation for clients across the public and private sectors. The firm "
                "combines deep domain expertise in contract administration with modern "
                "technology platforms to deliver measurable savings and operational "
                "efficiency improvements for its clients."
            ),
        },
        # ── Department structure ─────────────────────────────────────────
        # head_count values MUST sum to company.total_employees
        "departments": [
            {
                "name": "Human Resources",
                "code": "HR",
                "head_count": 12,
                "budget": 850000,
            },
            {
                "name": "Finance",
                "code": "FIN",
                "head_count": 18,
                "budget": 1200000,
            },
            {
                "name": "Legal & Compliance",
                "code": "LEGAL",
                "head_count": 10,
                "budget": 950000,
            },
            {
                "name": "Operations",
                "code": "OPS",
                "head_count": 35,
                "budget": 2800000,
            },
            {
                "name": "Procurement",
                "code": "PROC",
                "head_count": 42,
                "budget": 3500000,
            },
            {
                "name": "Technology",
                "code": "TECH",
                "head_count": 20,
                "budget": 1800000,
            },
            {
                "name": "Executive",
                "code": "EXEC",
                "head_count": 10,
                "budget": 1500000,
            },
        ],
        # ── Role hierarchy ───────────────────────────────────────────────
        "role_levels": ["junior", "senior", "manager", "director"],
        # ── Quantifiable policy rules ────────────────────────────────────
        # These become guardrail thresholds AND document-generation seeds
        "policy_rules": {
            "overtime_cap_weekly_hours": 10,
            "max_purchase_order_junior": 5000,
            "max_purchase_order_senior": 50000,
            "max_purchase_order_director": 500000,
            "annual_leave_days": 25,
            "probation_months": 6,
            "expense_approval_threshold": 500,
            "contract_renewal_notice_days": 90,
            "performance_review_cycle_months": 6,
            "vendor_payment_terms_days": 30,
        },
        # ── Financial highlights (3 years) ───────────────────────────────
        "financials": {
            "2023": {
                "revenue": 12400000,
                "total_payroll": 6800000,
                "procurement_contracts_awarded": 87,
                "total_contract_value": 34500000,
            },
            "2024": {
                "revenue": 18700000,
                "total_payroll": 8200000,
                "procurement_contracts_awarded": 124,
                "total_contract_value": 52300000,
            },
            "2025": {
                "revenue": 24100000,
                "total_payroll": 9500000,
                "procurement_contracts_awarded": 156,
                "total_contract_value": 71800000,
            },
        },
        # ── Vendor ecosystem ─────────────────────────────────────────────
        "vendor_categories": [
            "IT Services",
            "Facilities Management",
            "Professional Services",
            "Office Supplies",
            "Logistics",
            "Construction Materials",
            "Consulting",
            "Software Licenses",
        ],
        # ── Contract metadata ────────────────────────────────────────────
        "contract_types": ["fixed_price", "time_and_materials", "framework"],
        "contract_statuses": ["draft", "active", "completed", "terminated"],
        # ── Salary bands (annual, GBP) ───────────────────────────────────
        "salary_bands": {
            "junior": {"min": 28000, "max": 38000},
            "senior": {"min": 42000, "max": 62000},
            "manager": {"min": 65000, "max": 85000},
            "director": {"min": 90000, "max": 130000},
        },
    }


def validate_profile(profile: dict) -> None:
    """Sanity-check internal consistency."""
    total_headcount = sum(d["head_count"] for d in profile["departments"])
    declared_total = profile["company"]["total_employees"]

    if total_headcount != declared_total:
        raise ValueError(
            f"Department head_counts sum to {total_headcount}, "
            f"but company.total_employees is {declared_total}"
        )

    # Ensure financials are in chronological order and growing
    years = sorted(profile["financials"].keys())
    for i in range(1, len(years)):
        prev_rev = profile["financials"][years[i - 1]]["revenue"]
        curr_rev = profile["financials"][years[i]]["revenue"]
        if curr_rev <= prev_rev:
            raise ValueError(
                f"Revenue should grow year-over-year, but "
                f"{years[i]} ({curr_rev}) <= {years[i-1]} ({prev_rev})"
            )

    print("  ✓ Head counts sum correctly")
    print("  ✓ Revenue grows year-over-year")


def main() -> None:
    """Generate and write the company profile."""
    print("=" * 60)
    print("Generating company profile...")
    print("=" * 60)

    profile = generate_profile()

    print("\nValidating internal consistency...")
    validate_profile(profile)

    # Ensure output directory exists
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Company profile written to {OUTPUT.relative_to(ROOT)}")
    print(f"   Company:     {profile['company']['name']}")
    print(f"   Industry:    {profile['company']['industry']}")
    print(f"   Departments: {len(profile['departments'])}")
    print(f"   Employees:   {profile['company']['total_employees']}")
    print(f"   Years:       {', '.join(sorted(profile['financials'].keys()))}")


if __name__ == "__main__":
    main()
