"""Generate synthetic database: seed all tables + create Postgres roles & RLS.

Reads data/company_profile.json (the 'company bible') and uses Faker
with a fixed seed so the database generates identical data every run.

After seeding the data, this script creates Postgres roles and
Row-Level Security policies — the REAL security boundary, not prompts.

Usage:
    # 1. Ensure Postgres is running:
    #    docker compose up -d
    #
    # 2. Generate the company profile first:
    #    uv run python scripts/generate_company_profile.py
    #
    # 3. Seed the database:
    #    uv run python scripts/generate_synthetic_db.py
"""

from __future__ import annotations

import json
import random
from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from faker import Faker
from sqlalchemy import text
from sqlalchemy.orm import Session

from core.db.models import (
    Base,
    Contract,
    ContractStatus,
    ContractType,
    Department,
    Employee,
    Invoice,
    InvoiceStatus,
    Payroll,
    POStatus,
    PurchaseOrder,
    RoleLevel,
    Vendor,
)
from core.db.session import get_engine

# ── Constants ────────────────────────────────────────────────────────────

ROOT = Path(__file__).resolve().parent.parent
PROFILE_PATH = ROOT / "data" / "company_profile.json"

# Fixed seed for reproducibility
SEED = 42
fake = Faker("en_GB")
Faker.seed(SEED)
random.seed(SEED)

# Job titles by role level
JOB_TITLES: dict[str, list[str]] = {
    "junior": [
        "Analyst", "Associate", "Coordinator", "Assistant",
        "Junior Consultant", "Graduate Trainee", "Support Specialist",
    ],
    "senior": [
        "Senior Analyst", "Senior Consultant", "Lead Specialist",
        "Senior Coordinator", "Principal Associate", "Team Lead",
    ],
    "manager": [
        "Manager", "Senior Manager", "Programme Manager",
        "Delivery Manager", "Operations Manager",
    ],
    "director": [
        "Director", "Head of Department", "Vice President",
        "Managing Director", "Chief Officer",
    ],
}

# Vendor name templates (combined with category for realism)
VENDOR_PREFIXES = [
    "Apex", "Pinnacle", "Vertex", "Summit", "Meridian",
    "Atlas", "Vanguard", "Catalyst", "Nexus", "Zenith",
    "Crestline", "Horizon", "Sterling", "Cobalt", "Keystone",
    "Ironbridge", "Calibre", "Fortress", "Eclipse", "Prism",
    "BlueOak", "Redstone", "Greenfield", "Silverline", "Goldmark",
    "TechBridge", "DataForge", "CloudPeak", "NetWave", "ByteCraft",
    "ProServe", "CoreLogic", "SwiftOps", "AlphaLink", "OmniFlow",
    "TradeWind", "NorthStar", "WestPoint", "EastGate", "SouthRidge",
]

VENDOR_SUFFIXES = [
    "Solutions", "Group", "Services", "Partners", "Ltd",
    "Consulting", "International", "Systems", "Technologies", "Associates",
]


# ═══════════════════════════════════════════════════════════════════════════
# Data Loading
# ═══════════════════════════════════════════════════════════════════════════


def load_profile() -> dict:
    """Load the company profile from the canonical JSON file."""
    if not PROFILE_PATH.exists():
        raise FileNotFoundError(
            f"Company profile not found at {PROFILE_PATH}.\n"
            "Run `uv run python scripts/generate_company_profile.py` first."
        )
    with open(PROFILE_PATH, encoding="utf-8") as f:
        return json.load(f)


# ═══════════════════════════════════════════════════════════════════════════
# Seeding Functions
# ═══════════════════════════════════════════════════════════════════════════


def seed_departments(session: Session, profile: dict) -> list[Department]:
    """Create departments from the company profile."""
    departments = []
    for dept_info in profile["departments"]:
        dept = Department(
            name=dept_info["name"],
            code=dept_info["code"],
            budget=Decimal(str(dept_info["budget"])),
        )
        session.add(dept)
        departments.append(dept)

    session.flush()  # Assign IDs
    print(f"  ✓ {len(departments)} departments created")
    return departments


def seed_employees(
    session: Session,
    profile: dict,
    departments: list[Department],
) -> list[Employee]:
    """Create employees distributed across departments per head_count."""
    salary_bands = profile["salary_bands"]
    employees = []

    for dept, dept_info in zip(departments, profile["departments"]):
        head_count = dept_info["head_count"]

        # Distribute role levels: ~50% junior, ~25% senior, ~15% manager, ~10% director
        role_distribution = _distribute_roles(head_count)

        for role_level, count in role_distribution.items():
            for _ in range(count):
                band = salary_bands[role_level]
                first_name = fake.first_name()
                last_name = fake.last_name()
                email = f"{first_name.lower()}.{last_name.lower()}@aegisprocurement.co.uk"

                # Ensure unique email by appending a number if needed
                existing_emails = {e.email for e in employees}
                base_email = email
                counter = 1
                while email in existing_emails:
                    email = f"{first_name.lower()}.{last_name.lower()}{counter}@aegisprocurement.co.uk"
                    counter += 1

                emp = Employee(
                    first_name=first_name,
                    last_name=last_name,
                    email=email,
                    department_id=dept.id,
                    role_level=RoleLevel(role_level),
                    title=f"{random.choice(JOB_TITLES[role_level])} — {dept.name}",
                    hire_date=_random_hire_date(),
                    is_active=random.random() > 0.05,  # 95% active
                )
                session.add(emp)
                employees.append(emp)

    session.flush()
    print(f"  ✓ {len(employees)} employees created")
    return employees


def seed_payroll(session: Session, employees: list[Employee], profile: dict) -> None:
    """Create 3 years of monthly payroll records per employee."""
    salary_bands = profile["salary_bands"]
    payroll_count = 0

    for emp in employees:
        band = salary_bands[emp.role_level.value]
        annual_salary = Decimal(str(random.randint(band["min"], band["max"])))
        monthly_salary = (annual_salary / 12).quantize(Decimal("0.01"))

        # Generate payroll for Jan 2023 → Dec 2025 (36 months)
        for year in range(2023, 2026):
            # Only generate records from hire date onwards
            for month in range(1, 13):
                period_start = date(year, month, 1)
                _, last_day = monthrange(year, month)
                period_end = date(year, month, last_day)

                if period_start < emp.hire_date:
                    continue

                # Random overtime (30% chance, capped at 10 hrs/week ≈ 40 hrs/month)
                overtime_hours = Decimal("0")
                if random.random() < 0.3:
                    overtime_hours = Decimal(str(round(random.uniform(1, 40), 2)))

                hourly_rate = (annual_salary / 2080).quantize(Decimal("0.01"))  # ~40hr/week
                overtime_pay = (overtime_hours * hourly_rate * Decimal("1.5")).quantize(
                    Decimal("0.01")
                )

                # Deductions: ~20-30% of gross for tax, NI, pension
                gross = monthly_salary + overtime_pay
                deduction_rate = Decimal(str(round(random.uniform(0.20, 0.30), 4)))
                deductions = (gross * deduction_rate).quantize(Decimal("0.01"))
                net_pay = (gross - deductions).quantize(Decimal("0.01"))

                payroll_record = Payroll(
                    employee_id=emp.id,
                    pay_period_start=period_start,
                    pay_period_end=period_end,
                    base_salary=monthly_salary,
                    overtime_hours=overtime_hours,
                    overtime_pay=overtime_pay,
                    deductions=deductions,
                    net_pay=net_pay,
                )
                session.add(payroll_record)
                payroll_count += 1

    session.flush()
    print(f"  ✓ {payroll_count} payroll records created")


def seed_vendors(session: Session, profile: dict) -> list[Vendor]:
    """Create vendors distributed across the company's vendor categories."""
    categories = profile["vendor_categories"]
    vendors = []
    used_names: set[str] = set()

    # ~5 vendors per category
    for category in categories:
        num_vendors = random.randint(4, 7)
        for _ in range(num_vendors):
            # Generate a unique vendor name
            while True:
                prefix = random.choice(VENDOR_PREFIXES)
                suffix = random.choice(VENDOR_SUFFIXES)
                name = f"{prefix} {suffix}"
                if name not in used_names:
                    used_names.add(name)
                    break

            vendor = Vendor(
                name=name,
                category=category,
                contact_email=fake.company_email(),
                contact_phone=fake.phone_number(),
                address=fake.address(),
                is_approved=random.random() > 0.15,  # 85% approved
                rating=Decimal(str(round(random.uniform(2.0, 5.0), 2))) if random.random() > 0.1 else None,
            )
            session.add(vendor)
            vendors.append(vendor)

    session.flush()
    print(f"  ✓ {len(vendors)} vendors created")
    return vendors


def seed_contracts(
    session: Session,
    profile: dict,
    vendors: list[Vendor],
    departments: list[Department],
) -> list[Contract]:
    """Create contracts distributed across years per financial highlights."""
    financials = profile["financials"]
    contracts = []
    contract_counter = 0

    # Only use approved vendors for contracts
    approved_vendors = [v for v in vendors if v.is_approved]
    # Exclude Executive from contract-owning departments
    contract_depts = [d for d in departments if d.code != "EXEC"]

    for year_str, fin in financials.items():
        year = int(year_str)
        num_contracts = fin["procurement_contracts_awarded"]
        total_value = fin["total_contract_value"]
        avg_value = total_value / num_contracts

        for _ in range(num_contracts):
            contract_counter += 1
            vendor = random.choice(approved_vendors)
            dept = random.choice(contract_depts)

            # Value varies around the average (±60%)
            value = Decimal(str(round(avg_value * random.uniform(0.4, 1.6), 2)))

            start_date = date(year, random.randint(1, 12), random.randint(1, 28))
            duration_days = random.randint(90, 730)  # 3 months to 2 years
            end_date = start_date + timedelta(days=duration_days)

            # Status depends on whether the contract period has passed
            today = date(2026, 1, 1)
            if end_date < today:
                status = random.choice([ContractStatus.completed, ContractStatus.terminated])
                # 90% completed, 10% terminated
                status = ContractStatus.completed if random.random() > 0.1 else ContractStatus.terminated
            elif start_date <= today <= end_date:
                status = ContractStatus.active
            else:
                status = ContractStatus.draft

            contract = Contract(
                contract_number=f"AEGIS-{year}-{contract_counter:04d}",
                vendor_id=vendor.id,
                department_id=dept.id,
                title=f"{vendor.category} — {fake.catch_phrase()}",
                description=fake.paragraph(nb_sentences=3),
                value=value,
                start_date=start_date,
                end_date=end_date,
                status=status,
                contract_type=random.choice(list(ContractType)),
            )
            session.add(contract)
            contracts.append(contract)

    session.flush()
    print(f"  ✓ {len(contracts)} contracts created")
    return contracts


def seed_purchase_orders(
    session: Session,
    profile: dict,
    contracts: list[Contract],
    employees: list[Employee],
) -> list[PurchaseOrder]:
    """Create purchase orders linked to contracts, respecting role-based limits."""
    policy = profile["policy_rules"]
    purchase_orders = []
    po_counter = 0

    # Group employees by department for realistic 'requested_by' assignment
    dept_employees: dict[int, list[Employee]] = {}
    dept_managers: dict[int, list[Employee]] = {}
    for emp in employees:
        if emp.is_active:
            dept_employees.setdefault(emp.department_id, []).append(emp)
            if emp.role_level.value in ("manager", "director"):
                dept_managers.setdefault(emp.department_id, []).append(emp)

    # ~2-3 POs per active contract
    active_contracts = [c for c in contracts if c.status in (ContractStatus.active, ContractStatus.completed)]

    for contract in active_contracts:
        num_pos = random.randint(1, 4)
        dept_emps = dept_employees.get(contract.department_id, [])
        dept_mgrs = dept_managers.get(contract.department_id, [])

        if not dept_emps:
            continue

        for _ in range(num_pos):
            po_counter += 1
            requester = random.choice(dept_emps)

            # PO amount based on requester's role limit
            role_limit_key = f"max_purchase_order_{requester.role_level.value}"
            max_amount = policy.get(role_limit_key, policy["max_purchase_order_junior"])
            amount = Decimal(str(round(random.uniform(100, max_amount), 2)))

            # Approved by a manager/director if one exists
            approver = random.choice(dept_mgrs) if dept_mgrs else None

            # Status distribution
            status_weights = [
                (POStatus.fulfilled, 0.5),
                (POStatus.approved, 0.25),
                (POStatus.pending, 0.15),
                (POStatus.rejected, 0.1),
            ]
            status = random.choices(
                [s for s, _ in status_weights],
                weights=[w for _, w in status_weights],
            )[0]

            po = PurchaseOrder(
                po_number=f"PO-{po_counter:05d}",
                contract_id=contract.id,
                vendor_id=contract.vendor_id,
                department_id=contract.department_id,
                requested_by=requester.id,
                approved_by=approver.id if approver and status != POStatus.pending else None,
                amount=amount,
                description=fake.sentence(nb_words=8),
                status=status,
            )
            session.add(po)
            purchase_orders.append(po)

    session.flush()
    print(f"  ✓ {len(purchase_orders)} purchase orders created")
    return purchase_orders


def seed_invoices(session: Session, purchase_orders: list[PurchaseOrder], profile: dict) -> None:
    """Create invoices for fulfilled/approved purchase orders."""
    payment_terms = profile["policy_rules"]["vendor_payment_terms_days"]
    invoice_count = 0
    inv_counter = 0

    billable_pos = [
        po for po in purchase_orders
        if po.status in (POStatus.fulfilled, POStatus.approved)
    ]

    for po in billable_pos:
        inv_counter += 1
        # Invoice amount ≈ PO amount (occasionally with minor adjustments)
        adjustment = Decimal(str(round(random.uniform(0.95, 1.05), 4)))
        amount_due = (po.amount * adjustment).quantize(Decimal("0.01"))

        due_date = date(2025, random.randint(1, 12), random.randint(1, 28))
        today = date(2026, 1, 1)

        # Determine payment status
        if po.status == POStatus.fulfilled:
            if random.random() > 0.1:
                # 90% paid
                paid_date = due_date - timedelta(days=random.randint(0, payment_terms))
                status = InvoiceStatus.paid
                amount_paid = amount_due
            else:
                # 10% disputed
                paid_date = None
                status = InvoiceStatus.disputed
                amount_paid = Decimal("0")
        else:
            # Approved but not fulfilled — pending or overdue
            paid_date = None
            amount_paid = Decimal("0")
            status = InvoiceStatus.overdue if due_date < today else InvoiceStatus.pending

        invoice = Invoice(
            invoice_number=f"INV-{inv_counter:05d}",
            purchase_order_id=po.id,
            vendor_id=po.vendor_id,
            amount_due=amount_due,
            amount_paid=amount_paid,
            due_date=due_date,
            paid_date=paid_date,
            status=status,
        )
        session.add(invoice)
        invoice_count += 1

    session.flush()
    print(f"  ✓ {invoice_count} invoices created")


# ═══════════════════════════════════════════════════════════════════════════
# Postgres Roles & Row-Level Security
# ═══════════════════════════════════════════════════════════════════════════


def create_roles_and_rls(engine) -> None:
    """Create Postgres roles, GRANT/REVOKE permissions, and RLS policies.

    This is the REAL security boundary — not prompts, not application code.
    A junior_staff Postgres connection genuinely cannot SELECT from payroll.
    """
    print("\n  Setting up Postgres roles & RLS...")

    with engine.connect() as conn:
        # ── Register the custom GUC variable for department context ──────
        # This allows SET app.department_id = '3' per session for RLS
        conn.execute(text("""
            DO $$
            BEGIN
                -- Create the custom GUC namespace if it doesn't exist
                PERFORM set_config('app.department_id', '0', false);
            EXCEPTION
                WHEN OTHERS THEN NULL;
            END $$;
        """))

        # ── Create roles (idempotent) ────────────────────────────────────
        roles = ["app_admin", "manager", "junior_staff", "compliance_officer"]
        for role in roles:
            conn.execute(text(f"""
                DO $$
                BEGIN
                    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{role}') THEN
                        CREATE ROLE {role} NOLOGIN;
                    END IF;
                END $$;
            """))
            print(f"    ✓ Role '{role}' ensured")

        # ── Grant the app roles to the connecting user (postgres) ────────
        # So SET ROLE actually works from the superuser session
        for role in roles:
            conn.execute(text(f"GRANT {role} TO postgres"))

        # ── Table-level permissions ──────────────────────────────────────
        all_tables = [
            "departments", "employees", "payroll",
            "vendors", "contracts", "purchase_orders", "invoices",
        ]

        # app_admin: full read access to everything
        for table in all_tables:
            conn.execute(text(f"GRANT SELECT ON {table} TO app_admin"))

        # compliance_officer: read-only on everything (audit role)
        for table in all_tables:
            conn.execute(text(f"GRANT SELECT ON {table} TO compliance_officer"))

        # manager: read on most tables, RLS will filter by department
        for table in all_tables:
            conn.execute(text(f"GRANT SELECT ON {table} TO manager"))

        # junior_staff: read on most tables EXCEPT payroll
        for table in all_tables:
            if table == "payroll":
                conn.execute(text(f"REVOKE ALL ON {table} FROM junior_staff"))
            else:
                conn.execute(text(f"GRANT SELECT ON {table} TO junior_staff"))

        print("    ✓ Table-level GRANT/REVOKE applied")

        # ── Enable Row-Level Security ────────────────────────────────────

        # RLS on employees: managers and junior_staff only see their department
        conn.execute(text("ALTER TABLE employees ENABLE ROW LEVEL SECURITY"))
        conn.execute(text("DROP POLICY IF EXISTS dept_isolation_employees ON employees"))
        conn.execute(text("""
            CREATE POLICY dept_isolation_employees ON employees
                FOR SELECT
                TO manager, junior_staff
                USING (department_id = current_setting('app.department_id', true)::int)
        """))

        # RLS on contracts: managers and junior_staff only see their department's contracts
        conn.execute(text("ALTER TABLE contracts ENABLE ROW LEVEL SECURITY"))
        conn.execute(text("DROP POLICY IF EXISTS dept_isolation_contracts ON contracts"))
        conn.execute(text("""
            CREATE POLICY dept_isolation_contracts ON contracts
                FOR SELECT
                TO manager, junior_staff
                USING (department_id = current_setting('app.department_id', true)::int)
        """))

        # RLS on purchase_orders: managers and junior_staff only see their department's POs
        conn.execute(text("ALTER TABLE purchase_orders ENABLE ROW LEVEL SECURITY"))
        conn.execute(text("DROP POLICY IF EXISTS dept_isolation_pos ON purchase_orders"))
        conn.execute(text("""
            CREATE POLICY dept_isolation_pos ON purchase_orders
                FOR SELECT
                TO manager, junior_staff
                USING (department_id = current_setting('app.department_id', true)::int)
        """))

        # RLS on payroll: only managers can see payroll for their department
        # (junior_staff already REVOKED at table level, but belt-and-suspenders)
        conn.execute(text("ALTER TABLE payroll ENABLE ROW LEVEL SECURITY"))
        conn.execute(text("DROP POLICY IF EXISTS dept_isolation_payroll ON payroll"))
        conn.execute(text("""
            CREATE POLICY dept_isolation_payroll ON payroll
                FOR SELECT
                TO manager
                USING (
                    employee_id IN (
                        SELECT id FROM employees
                        WHERE department_id = current_setting('app.department_id', true)::int
                    )
                )
        """))

        # app_admin and compliance_officer bypass RLS (full visibility)
        conn.execute(text("ALTER TABLE employees FORCE ROW LEVEL SECURITY"))
        conn.execute(text("ALTER TABLE contracts FORCE ROW LEVEL SECURITY"))
        conn.execute(text("ALTER TABLE purchase_orders FORCE ROW LEVEL SECURITY"))
        conn.execute(text("ALTER TABLE payroll FORCE ROW LEVEL SECURITY"))

        # Grant bypass to admin and compliance roles
        for role in ["app_admin", "compliance_officer"]:
            for table in ["employees", "contracts", "purchase_orders", "payroll"]:
                conn.execute(text(f"DROP POLICY IF EXISTS {role}_bypass_{table} ON {table}"))
                conn.execute(text(f"""
                    CREATE POLICY {role}_bypass_{table} ON {table}
                        FOR SELECT
                        TO {role}
                        USING (true)
                """))

        print("    ✓ Row-Level Security policies applied")
        conn.commit()


# ═══════════════════════════════════════════════════════════════════════════
# Helper Functions
# ═══════════════════════════════════════════════════════════════════════════


def _distribute_roles(head_count: int) -> dict[str, int]:
    """Distribute role levels within a department.

    Roughly: 50% junior, 25% senior, 15% manager, 10% director (min 1 each if enough staff).
    """
    if head_count <= 0:
        return {}
    if head_count == 1:
        return {"director": 1}
    if head_count == 2:
        return {"director": 1, "manager": 1}
    if head_count <= 4:
        return {"director": 1, "manager": 1, "junior": head_count - 2}

    directors = max(1, round(head_count * 0.08))
    managers = max(1, round(head_count * 0.15))
    seniors = max(1, round(head_count * 0.27))
    juniors = head_count - directors - managers - seniors

    return {
        "director": directors,
        "manager": managers,
        "senior": seniors,
        "junior": max(0, juniors),
    }


def _random_hire_date() -> date:
    """Generate a hire date between company founding (2019) and end of 2025."""
    start = date(2019, 3, 1)
    end = date(2025, 12, 31)
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════


def main() -> None:
    """Seed the entire database from the company profile."""
    print("=" * 60)
    print("Generating synthetic database...")
    print("=" * 60)

    profile = load_profile()
    engine = get_engine()

    # Drop and recreate all tables
    print("\n  Dropping existing tables...")
    Base.metadata.drop_all(engine)
    print("  Creating tables from models...")
    Base.metadata.create_all(engine)
    print("  ✓ Schema created\n")

    # Seed data in dependency order
    print("  Seeding data (Faker seed={})...".format(SEED))
    with Session(engine) as session:
        departments = seed_departments(session, profile)
        employees = seed_employees(session, profile, departments)
        seed_payroll(session, employees, profile)
        vendors = seed_vendors(session, profile)
        contracts = seed_contracts(session, profile, vendors, departments)
        purchase_orders = seed_purchase_orders(session, profile, contracts, employees)
        seed_invoices(session, purchase_orders, profile)
        session.commit()
        print("\n  ✓ All data committed")

    # Create Postgres roles and RLS
    create_roles_and_rls(engine)

    print("\n" + "=" * 60)
    print("✅ Database seeded successfully!")
    print("=" * 60)
    print(f"\n  Company: {profile['company']['name']}")
    print(f"  DB URL:  {engine.url}")
    print("\n  Next steps:")
    print("    1. Test RLS: connect as junior_staff, try SELECT * FROM payroll")
    print("    2. Test dept filter: SET app.department_id = '1'; SELECT * FROM contracts")
    print("    3. Start writing evals/datasets/sql_eval_set.jsonl")


if __name__ == "__main__":
    main()
