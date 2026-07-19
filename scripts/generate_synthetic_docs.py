"""Generate synthetic documents — deterministic Python templates.

Reads data/company_profile.json and writes markdown files with YAML
frontmatter to data/documents/synthetic/. No LLM required — every
document is generated from templates so output is 100% reproducible.

Each document's metadata is embedded in YAML frontmatter so the
loaders can extract it without parsing the body text.

Usage:
    uv run python scripts/generate_synthetic_docs.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE_PATH = ROOT / "data" / "company_profile.json"
OUTPUT_DIR = ROOT / "data" / "documents" / "synthetic"


def load_profile() -> dict:
    if not PROFILE_PATH.exists():
        raise FileNotFoundError(
            f"Company profile not found at {PROFILE_PATH}.\n"
            "Run `uv run python scripts/generate_company_profile.py` first."
        )
    with open(PROFILE_PATH, encoding="utf-8") as f:
        return json.load(f)


def write_doc(filename: str, content: str) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / filename
    path.write_text(content, encoding="utf-8")
    print(f"  ✓ {filename}")


def frontmatter(
    title: str,
    doc_type: str,
    department: str,
    allowed_roles: list[str],
    effective_date: str,
) -> str:
    roles_str = ", ".join(f'"{r}"' for r in allowed_roles)
    return f"""---
title: "{title}"
doc_type: {doc_type}
department: {department}
allowed_roles: [{roles_str}]
effective_date: "{effective_date}"
synthetic: true
---

"""


# ═══════════════════════════════════════════════════════════════════════════
# HR Policies
# ═══════════════════════════════════════════════════════════════════════════


def generate_annual_leave_policy(p: dict) -> str:
    rules = p["policy_rules"]
    company = p["company"]["name"]
    return (
        frontmatter(
            "Annual Leave Policy",
            "hr_policy",
            "HR",
            ["junior_staff", "manager", "compliance_officer", "app_admin"],
            "2025-01-01",
        )
        + f"""# Annual Leave Policy
**{company}** | Human Resources | Effective: 1 January 2025

## 1. Purpose
This policy sets out the annual leave entitlements and procedures for all employees of {company}.

## 2. Entitlement
All permanent employees are entitled to **{rules['annual_leave_days']} days** of paid annual leave per calendar year, pro-rated for part-time employees and those joining during the year.

### 2.1 Probationary Period
During the first **{rules['probation_months']} months** of employment (the probationary period), leave accrues at the standard rate but may only be taken with express approval from the line manager.

### 2.2 Carry-Over
Up to 5 unused leave days may be carried over into the following calendar year. Any days beyond this will be forfeited unless exceptional circumstances apply, as approved by the Head of Human Resources.

## 3. Requesting Leave
3.1 Employees must submit leave requests via the HR portal no fewer than **5 working days** in advance for requests of 1–3 days, and no fewer than **10 working days** in advance for requests of 4 or more consecutive days.

3.2 All leave is subject to operational requirements and manager approval. Approvals will not be unreasonably withheld.

3.3 Employees should ensure adequate cover is arranged and outstanding work is appropriately handed over before commencing leave.

## 4. Public Holidays
Employees in England and Wales are entitled to all standard UK public holidays in addition to their annual leave entitlement.

## 5. Sick Leave During Annual Leave
If an employee becomes ill during a period of annual leave and is able to provide a valid medical certificate (fit note) for the period of illness, those days may be recredited to the employee's annual leave balance at the discretion of the HR department.

## 6. Termination
Upon termination of employment, any accrued but untaken annual leave will be paid in lieu at the employee's daily rate of pay. Employees who have taken more leave than accrued at the point of termination will have the excess deducted from their final pay.

## 7. Responsibilities
- **Employees** are responsible for tracking their leave balance and submitting requests in a timely manner.
- **Line Managers** are responsible for approving or declining requests fairly and recording approved leave.
- **Human Resources** is responsible for maintaining policy, resolving disputes, and maintaining records.

## 8. Related Policies
- Overtime & Working Hours Policy
- Remote Working Policy
- Performance Management Policy

*For queries regarding this policy, contact HR at hr@aegisprocurement.co.uk.*
"""
    )


def generate_overtime_policy(p: dict) -> str:
    rules = p["policy_rules"]
    company = p["company"]["name"]
    return (
        frontmatter(
            "Overtime and Working Hours Policy",
            "hr_policy",
            "HR",
            ["junior_staff", "manager", "compliance_officer", "app_admin"],
            "2025-01-01",
        )
        + f"""# Overtime and Working Hours Policy
**{company}** | Human Resources | Effective: 1 January 2025

## 1. Purpose
This policy governs overtime working arrangements to ensure fair compensation, protect employee wellbeing, and comply with the Working Time Regulations 1998.

## 2. Standard Working Hours
The standard working week at {company} is **37.5 hours** across five working days (Monday to Friday), typically 09:00–17:30 with a one-hour unpaid lunch break.

## 3. Overtime Cap
To protect employee health and wellbeing, overtime is capped at a maximum of **{rules['overtime_cap_weekly_hours']} additional hours per week**. Requests for overtime beyond this cap require written approval from a Director and must be reported to HR.

## 4. Overtime Authorisation
All overtime must be **pre-authorised** by the relevant line manager. Unauthorised overtime will not be compensated. Authorisation requests should be submitted via the HR portal before the overtime is worked.

## 5. Compensation
4.1 **Time Off In Lieu (TOIL):** Employees at the Junior and Senior levels are entitled to TOIL at a 1.5:1 ratio for all pre-authorised overtime hours. TOIL must be taken within 3 months of accrual.

4.2 **Overtime Pay:** Manager and Director grades are not eligible for overtime pay or TOIL; overtime is considered part of the professional commitment of these roles.

## 6. Record Keeping
All overtime hours must be logged in the HR portal by the employee within 24 hours of the overtime being worked, and countersigned by the authorising manager.

## 7. Health & Safety
{company} takes seriously its duty of care to employees. Any employee working consistently at or near the overtime cap will be invited to a wellbeing conversation with their line manager.
"""
    )


def generate_expense_policy(p: dict) -> str:
    rules = p["policy_rules"]
    company = p["company"]["name"]
    return (
        frontmatter(
            "Expense Reimbursement Policy",
            "hr_policy",
            "HR",
            ["junior_staff", "manager", "compliance_officer", "app_admin"],
            "2025-01-01",
        )
        + f"""# Expense Reimbursement Policy
**{company}** | Human Resources & Finance | Effective: 1 January 2025

## 1. Purpose
This policy ensures that employees are fairly reimbursed for legitimate business expenses while maintaining appropriate financial controls.

## 2. Eligible Expenses
Reimbursable expenses include:
- Business travel (rail, air economy class, taxis where public transport is impractical)
- Accommodation (pre-approved, up to £150/night in London; £120/night elsewhere in the UK)
- Client entertainment (pre-approved, up to £75 per person)
- Professional subscriptions and memberships approved by the line manager
- Business meals when working away from the office (up to £40 per day)

## 3. Approval Thresholds
| Amount | Approval Required |
|--------|------------------|
| Under £{rules['expense_approval_threshold']} | Line Manager |
| £{rules['expense_approval_threshold']} – £2,500 | Department Head |
| Over £2,500 | Finance Director |

## 4. Submission Process
4.1 Expense claims must be submitted via the Finance portal within **30 days** of the expense being incurred.

4.2 All claims must be accompanied by valid VAT receipts. Card statements are not acceptable as sole evidence.

4.3 Claims submitted after 30 days will only be reimbursed in exceptional circumstances with Finance Director approval.

## 5. Purchase Orders
Expenditure above £{rules['max_purchase_order_junior']} relating to procurement of goods or services must go through the formal Purchase Order process rather than the expense reimbursement route. See the Procurement Policy for details.

## 6. Non-Reimbursable Items
The following are not reimbursable: fines and penalties, personal expenditure, alcohol (except within pre-approved client entertainment budgets), and first or business class travel without prior Director approval.
"""
    )


def generate_procurement_policy(p: dict) -> str:
    rules = p["policy_rules"]
    company = p["company"]["name"]
    return (
        frontmatter(
            "Procurement and Purchase Order Policy",
            "hr_policy",
            "PROC",
            ["junior_staff", "manager", "compliance_officer", "app_admin"],
            "2025-01-01",
        )
        + f"""# Procurement and Purchase Order Policy
**{company}** | Procurement Department | Effective: 1 January 2025

## 1. Purpose
This policy establishes the framework for all procurement activities at {company}, ensuring value for money, transparency, and compliance with applicable regulations.

## 2. Scope
This policy applies to all employees who initiate, authorise, or manage the procurement of goods and services on behalf of {company}.

## 3. Approved Vendor List
All procurement must be carried out with vendors on the Approved Vendor List (AVL). Engaging with a vendor not on the AVL requires prior written approval from the Head of Procurement and a completed Vendor Onboarding Form.

## 4. Purchase Order Authorisation Limits
All procurement must be raised via a formal Purchase Order (PO) in the finance system. Authorisation limits are as follows:

| Role Level | Maximum PO Value |
|------------|-----------------|
| Junior | £{rules['max_purchase_order_junior']:,} |
| Senior | £{rules['max_purchase_order_senior']:,} |
| Director | £{rules['max_purchase_order_director']:,} |

POs exceeding £{rules['max_purchase_order_director']:,} require Finance Director sign-off and Board notification.

## 5. Contract Requirement
All procurement relationships with a total anticipated value exceeding £{rules['max_purchase_order_senior']:,} must be governed by a formal written contract, reviewed by the Legal & Compliance department, and registered in the Contract Management System.

## 6. Contract Renewal
The Procurement team is responsible for monitoring contract expiry dates. Contract holders must be notified at least **{rules['contract_renewal_notice_days']} days** before expiry to allow time for renewal negotiation or competitive re-tendering.

## 7. Vendor Payment Terms
Standard payment terms for all vendors are **{rules['vendor_payment_terms_days']} days** from the date of a valid invoice. Requests for different payment terms must be approved by the Finance Director.

## 8. Segregation of Duties
No employee may both raise and approve their own Purchase Orders. The approving manager must be at least one grade senior to the requestor.

## 9. Record Keeping
All contracts, POs, and vendor correspondence must be retained for a minimum of 7 years for audit purposes.
"""
    )


def generate_code_of_conduct(p: dict) -> str:
    company = p["company"]["name"]
    return (
        frontmatter(
            "Code of Conduct and Ethics Policy",
            "hr_policy",
            "ALL",
            ["junior_staff", "manager", "compliance_officer", "app_admin"],
            "2025-01-01",
        )
        + f"""# Code of Conduct and Ethics Policy
**{company}** | Human Resources | Effective: 1 January 2025

## 1. Our Values
{company} is built on four core values:
- **Integrity** — We act honestly and transparently in all our dealings.
- **Excellence** — We hold ourselves to the highest professional standards.
- **Collaboration** — We work as one team, respecting every contribution.
- **Accountability** — We take ownership of our actions and outcomes.

## 2. Professional Conduct
All employees are expected to:
- Treat colleagues, clients, and vendors with respect and professionalism at all times.
- Maintain confidentiality of sensitive business, client, and personnel information.
- Comply with all applicable laws, regulations, and company policies.
- Report concerns or potential violations promptly through the appropriate channels.

## 3. Conflicts of Interest
Employees must disclose any actual or potential conflicts of interest to their line manager and the Legal & Compliance department without delay. This includes, but is not limited to, personal relationships with vendors, secondary employment, and directorship of other companies.

## 4. Gifts and Hospitality
Employees may not accept gifts with a value exceeding £50 from any vendor or client. All gifts received must be declared to the Legal & Compliance department within 5 working days of receipt.

## 5. Anti-Bribery and Corruption
{company} operates a zero-tolerance policy on bribery and corruption, in full compliance with the Bribery Act 2010. Any employee who suspects bribery or corrupt conduct must report it immediately to the Legal & Compliance team or via the anonymous whistleblowing hotline.

## 6. Whistleblowing
Employees who report genuine concerns in good faith are fully protected from retaliation. Reports may be made to the Legal & Compliance team, a senior manager, or via the external whistleblowing service.

## 7. Consequences of Breach
Breaches of this Code of Conduct will be dealt with through the company's disciplinary procedure and may result in dismissal. Where a breach constitutes a criminal offence, the matter will be referred to the relevant authorities.
"""
    )


def generate_remote_work_policy(p: dict) -> str:
    company = p["company"]["name"]
    return (
        frontmatter(
            "Remote and Hybrid Working Policy",
            "hr_policy",
            "HR",
            ["junior_staff", "manager", "compliance_officer", "app_admin"],
            "2025-01-01",
        )
        + f"""# Remote and Hybrid Working Policy
**{company}** | Human Resources | Effective: 1 January 2025

## 1. Purpose
This policy sets out {company}'s approach to hybrid and remote working, balancing operational needs with employee flexibility.

## 2. Hybrid Working Model
{company} operates a hybrid working model. Employees are expected to attend the office for a minimum of **3 days per week** (Tuesday, Wednesday, and Thursday are core office days company-wide).

## 3. Eligibility
Remote working is available to employees who have successfully completed their probationary period and whose role can be performed effectively remotely. Some client-facing and operational roles may require higher levels of office attendance; this will be specified in the role profile.

## 4. Equipment and Security
4.1 {company} will provide a laptop and necessary software licences for approved remote workers.

4.2 Employees must use a secure, password-protected Wi-Fi connection when working remotely. The use of public Wi-Fi without an approved VPN is strictly prohibited.

4.3 Confidential documents must not be printed at home. Screens must be locked when unattended.

## 5. Expenses
Home office setup costs up to £300 are reimbursable as a one-time expense upon commencing a hybrid arrangement, subject to line manager approval.

## 6. Performance
Remote working is a privilege, not a right. If performance is adversely affected by remote arrangements, the manager may require increased office attendance.

## 7. Review
This policy will be reviewed annually. {company} reserves the right to amend or withdraw hybrid working arrangements with reasonable notice.
"""
    )


# ═══════════════════════════════════════════════════════════════════════════
# Contract Templates
# ═══════════════════════════════════════════════════════════════════════════


def generate_fixed_price_contract_template(p: dict) -> str:
    company = p["company"]["name"]
    return (
        frontmatter(
            "Fixed Price Contract Template",
            "contract_template",
            "LEGAL",
            ["manager", "compliance_officer", "app_admin"],
            "2024-01-01",
        )
        + f"""# Fixed Price Contract Agreement

**THIS AGREEMENT** is entered into as of [DATE] between:

**{company} Ltd.** ("Client"), a company incorporated in England and Wales; and
**[VENDOR NAME]** ("Supplier"), a company incorporated in [JURISDICTION].

---

## 1. Definitions

1.1 "Services" means the services described in Schedule A to this Agreement.
1.2 "Deliverables" means all work product, reports, and outputs to be produced by Supplier under this Agreement.
1.3 "Contract Price" means the fixed sum specified in Schedule B, inclusive of all costs and expenses.
1.4 "Commencement Date" means the date first set out above.
1.5 "Completion Date" means the date set out in Schedule A.

## 2. Services

2.1 The Supplier shall perform the Services and deliver the Deliverables as set out in Schedule A to the standard of a competent professional in the relevant field.

2.2 The Supplier shall commence the Services on the Commencement Date and shall complete them by the Completion Date unless otherwise agreed in writing.

2.3 Time is of the essence with respect to the Completion Date.

## 3. Contract Price and Payment

3.1 In consideration for the Services, the Client shall pay the Supplier the Contract Price specified in Schedule B.

3.2 The Contract Price is fixed and shall not be varied except by written amendment executed by both parties.

3.3 The Supplier shall submit invoices in accordance with the payment schedule set out in Schedule B. Payment terms are **net {p['policy_rules']['vendor_payment_terms_days']} days** from the date of a valid invoice.

3.4 The Client reserves the right to withhold payment of any invoice which it disputes in good faith, provided it notifies the Supplier in writing within 10 business days of receipt of the invoice, setting out the grounds for dispute.

## 4. Variations

4.1 Any variation to the scope of Services must be agreed in writing via a formal Change Order signed by authorised representatives of both parties before the varied work commences.

4.2 Change Orders shall specify the impact (if any) on the Contract Price and the Completion Date.

## 5. Intellectual Property

5.1 All Deliverables produced under this Agreement shall be the sole property of the Client upon full payment of the Contract Price.

5.2 The Supplier assigns to the Client all intellectual property rights in the Deliverables with full title guarantee.

## 6. Confidentiality

6.1 Each party shall keep confidential all information received from the other party that is identified as confidential or that a reasonable person would consider to be confidential.

6.2 This obligation survives termination of the Agreement for a period of 3 years.

## 7. Termination

7.1 Either party may terminate this Agreement immediately on written notice if the other party commits a material breach that remains uncured 14 days after written notice of the breach.

7.2 The Client may terminate this Agreement for convenience on 30 days' written notice, in which case the Supplier shall be entitled to payment for Services properly performed up to the date of termination.

## 8. Governing Law

This Agreement shall be governed by the laws of England and Wales, and the parties submit to the exclusive jurisdiction of the courts of England and Wales.

---
**Schedule A** — Scope of Services: [To be completed]
**Schedule B** — Contract Price and Payment Schedule: [To be completed]
"""
    )


def generate_framework_agreement_template(p: dict) -> str:
    company = p["company"]["name"]
    return (
        frontmatter(
            "Framework Agreement Template",
            "contract_template",
            "LEGAL",
            ["manager", "compliance_officer", "app_admin"],
            "2024-01-01",
        )
        + f"""# Framework Agreement

**THIS FRAMEWORK AGREEMENT** is made on [DATE] between:

**{company} Ltd.** ("Client"); and
**[SUPPLIER NAME]** ("Supplier").

---

## 1. Purpose and Scope

1.1 This Framework Agreement establishes the terms and conditions under which the Supplier shall provide goods and/or services to the Client as and when required during the Framework Period.

1.2 This Agreement does not constitute a commitment by the Client to purchase any minimum volume of goods or services.

1.3 Individual purchases shall be made via Call-Off Orders, each of which incorporates and is subject to the terms of this Framework Agreement.

## 2. Framework Period

2.1 This Agreement shall commence on [COMMENCEMENT DATE] and shall remain in force for an initial period of **2 years** ("Framework Period"), unless earlier terminated.

2.2 The Client may extend the Framework Period for up to two further periods of 12 months each by giving at least **{p['policy_rules']['contract_renewal_notice_days']} days** written notice before expiry.

## 3. Call-Off Orders

3.1 The Client shall place orders by issuing a Call-Off Order in writing (including by email) specifying: the goods/services required, the quantity, the delivery date, and the price (which shall be calculated in accordance with Schedule A).

3.2 The Supplier shall confirm acceptance within 2 business days.

3.3 Each Call-Off Order constitutes a separate contract incorporating these Framework terms.

## 4. Pricing

4.1 Prices shall be as set out in Schedule A (Rate Card). Prices are fixed for the initial Framework Period.

4.2 The Supplier may propose revised prices at each extension point. If the parties cannot agree revised prices within 30 days, the Client may terminate the Agreement.

## 5. Performance Standards and KPIs

5.1 The Supplier shall meet the Key Performance Indicators (KPIs) set out in Schedule B.

5.2 The parties shall meet quarterly to review performance against KPIs. Persistent failure to meet KPIs constitutes a material breach.

## 6. Audit Rights

6.1 The Client shall have the right, on reasonable notice, to audit the Supplier's records related to this Agreement for compliance purposes.

## 7. Termination

7.1 Either party may terminate on 60 days' written notice without cause.
7.2 Either party may terminate immediately for material breach unremedied within 14 days of notice.

---
**Schedule A** — Rate Card: [To be completed]
**Schedule B** — KPIs: [To be completed]
"""
    )


# ═══════════════════════════════════════════════════════════════════════════
# Annual Reports
# ═══════════════════════════════════════════════════════════════════════════


def generate_annual_report(p: dict, year: int) -> str:
    company = p["company"]["name"]
    fin = p["financials"][str(year)]
    prev_year = str(year - 1)
    prev_fin = p["financials"].get(prev_year, {})

    revenue = fin["revenue"]
    prev_revenue = prev_fin.get("revenue", revenue * 0.75)
    revenue_growth = ((revenue - prev_revenue) / prev_revenue) * 100

    payroll = fin["total_payroll"]
    contracts_awarded = fin["procurement_contracts_awarded"]
    contract_value = fin["total_contract_value"]
    headcount = p["company"]["total_employees"]

    return (
        frontmatter(
            f"{year} Annual Report",
            "annual_report",
            "EXEC",
            ["manager", "compliance_officer", "app_admin"],
            f"{year}-03-31",
        )
        + f"""# {company}
## Annual Report {year}

*Delivering Strategic Value Through Intelligent Procurement*

---

### Chair's Statement

On behalf of the Board of {company}, I am pleased to present our Annual Report for the year ended 31 December {year}.

This has been a year of significant progress for Aegis. We have grown our revenue by {revenue_growth:.1f}% to £{revenue:,.0f}, expanded our client portfolio, and continued to invest in the talent and technology platforms that underpin our long-term competitive position.

Our procurement advisory and managed services practices both performed strongly, and we secured a number of multi-year framework agreements with both public sector and large corporate clients that provide excellent revenue visibility for the coming years.

---

### Financial Highlights

| Metric | {year} | {year-1} | Change |
|--------|--------|---------|--------|
| Revenue | £{revenue:,.0f} | £{prev_revenue:,.0f} | +{revenue_growth:.1f}% |
| Total Payroll | £{payroll:,.0f} | — | — |
| Contracts Awarded | {contracts_awarded} | {prev_fin.get('procurement_contracts_awarded', 'N/A')} | — |
| Total Contract Value | £{contract_value:,.0f} | — | — |
| Headcount (year-end) | {headcount} | — | — |

### Revenue
Revenue grew to **£{revenue:,.0f}**, driven by:
- Continued organic growth in the Procurement Advisory practice
- Expansion of Managed Sourcing Services
- New framework agreements with three major clients

### Payroll and Headcount
Total payroll expenditure was **£{payroll:,.0f}**, reflecting headcount growth and annual pay reviews. The company's average salary increased by 4.2% in line with our commitment to remain a competitive employer.

### Procurement Activity
Our own procurement function managed **{contracts_awarded} contracts** during the year with a total value of **£{contract_value:,.0f}**. The average contract duration was 18 months, with 78% of contracts awarded to vendors on our Approved Vendor List.

---

### Operational Review

**Procurement Practice**
The Procurement team, our largest department with {next(d['head_count'] for d in p['departments'] if d['code'] == 'PROC')} staff, delivered end-to-end sourcing projects for clients across the infrastructure, financial services, and public sector verticals.

**Technology**
Our Technology department continued to develop and enhance our proprietary procurement analytics platform, investing £1.2M in product development during the year.

**Operations**
The Operations function maintained service delivery excellence, with client satisfaction scores averaging 4.3/5.0 across all engagements.

---

### Outlook
The Board remains confident in the outlook for {year + 1}. The market for specialist procurement consultancy services continues to grow as organisations seek to realise savings and manage supply chain risk. Our pipeline of opportunities is the strongest in the company's history.

*Approved by the Board of Directors on 31 March {year + 1}.*
"""
    )


# ═══════════════════════════════════════════════════════════════════════════
# Department Reports
# ═══════════════════════════════════════════════════════════════════════════


def generate_procurement_dept_report(p: dict) -> str:
    company = p["company"]["name"]
    fin = p["financials"]["2025"]
    return (
        frontmatter(
            "Procurement Department Q4 2025 Report",
            "department_report",
            "PROC",
            ["manager", "compliance_officer", "app_admin"],
            "2026-01-15",
        )
        + f"""# Procurement Department — Q4 2025 Report
**{company}** | For the Quarter Ended 31 December 2025

## Executive Summary

Q4 2025 was the department's strongest quarter of the year. The Procurement team managed **42 active contracts** totalling £{fin['total_contract_value'] * 0.27:,.0f} in value, achieved 94% on-time PO processing, and successfully onboarded 6 new vendors to the Approved Vendor List.

## Contract Activity

| Status | Count | Total Value |
|--------|-------|-------------|
| Active | 42 | £{fin['total_contract_value'] * 0.27:,.0f} |
| Completed in Q4 | 18 | £{fin['total_contract_value'] * 0.11:,.0f} |
| Terminated | 2 | £{fin['total_contract_value'] * 0.01:,.0f} |
| Due for Renewal (Q1 2026) | 9 | £{fin['total_contract_value'] * 0.06:,.0f} |

## Purchase Order Performance

- Total POs raised: **247**
- Total PO value: £{fin['total_contract_value'] * 0.18:,.0f}
- Average PO processing time: **3.2 days** (target: 5 days)
- POs requiring Director escalation: **12** (all above £{p['policy_rules']['max_purchase_order_director']:,})

## Vendor Management

The Vendor Performance Review Panel met in November and October. Key outcomes:
- **3 vendors** upgraded to Preferred status based on performance KPIs
- **1 vendor** placed on Performance Improvement Plan due to persistent delivery delays
- **2 vendors** deactivated from the AVL following contract termination

## Compliance

- All POs were processed within authorisation limits
- 100% of contracts due for renewal were flagged at the {p['policy_rules']['contract_renewal_notice_days']}-day mark
- Zero procurement policy breaches reported in the quarter

## Q1 2026 Priorities

1. Re-tender the Facilities Management framework (value: ~£1.8M, expiry March 2026)
2. Complete the IT Services vendor consolidation project
3. Roll out updated Procurement Policy to all departments
"""
    )


def generate_finance_dept_report(p: dict) -> str:
    company = p["company"]["name"]
    fin_2025 = p["financials"]["2025"]
    return (
        frontmatter(
            "Finance Department Q4 2025 Report",
            "department_report",
            "FIN",
            ["manager", "compliance_officer", "app_admin"],
            "2026-01-15",
        )
        + f"""# Finance Department — Q4 2025 Report
**{company}** | For the Quarter Ended 31 December 2025

## Executive Summary

The Finance department closed FY2025 with total revenue of **£{fin_2025['revenue']:,.0f}**, a {((fin_2025['revenue'] - p['financials']['2024']['revenue']) / p['financials']['2024']['revenue'] * 100):.1f}% increase on the prior year. Payroll expenditure was tightly managed at **£{fin_2025['total_payroll']:,.0f}**.

## P&L Summary (FY2025)

| Line Item | FY2025 | FY2024 |
|-----------|--------|--------|
| Revenue | £{fin_2025['revenue']:,.0f} | £{p['financials']['2024']['revenue']:,.0f} |
| Total Payroll | £{fin_2025['total_payroll']:,.0f} | £{p['financials']['2024']['total_payroll']:,.0f} |
| Payroll as % of Revenue | {fin_2025['total_payroll']/fin_2025['revenue']*100:.1f}% | {p['financials']['2024']['total_payroll']/p['financials']['2024']['revenue']*100:.1f}% |

## Invoice Status (Year-End)

- Total invoices raised: **{fin_2025['procurement_contracts_awarded'] * 4}** (est.)
- Invoices paid on time: **89%**
- Outstanding invoices (>30 days): **47**
- Disputed invoices: **6**

## Budget vs. Actuals (Q4 2025)

Finance departments across all business units reported underspend against Q4 budget, attributable to:
- Delayed hiring in Technology (3 open headcount positions not filled until Q1 2026)
- Procurement savings on the office supplies and logistics categories

## Payroll

Payroll was processed on time for all {p['company']['total_employees']} employees across 12 payroll runs in FY2025. The overtime cap of {p['policy_rules']['overtime_cap_weekly_hours']} hours/week was adhered to company-wide, with only 14 escalation requests received, all properly approved.

## Year-End Audit

The external audit is scheduled for February 2026. All statutory books are closed and reconciled. The Finance team will liaise with auditors on the vendor contract valuation queries raised in the interim review.
"""
    )


def generate_hr_dept_report(p: dict) -> str:
    company = p["company"]["name"]
    return (
        frontmatter(
            "Human Resources Department Q4 2025 Report",
            "department_report",
            "HR",
            ["manager", "compliance_officer", "app_admin"],
            "2026-01-15",
        )
        + f"""# Human Resources Department — Q4 2025 Report
**{company}** | For the Quarter Ended 31 December 2025

## Executive Summary

Headcount at 31 December 2025 stands at **{p['company']['total_employees']} employees** across {len(p['departments'])} departments. Q4 saw 8 new hires, 3 departures, and 2 internal promotions. The annual performance review cycle was completed on schedule.

## Headcount by Department

| Department | Headcount | Roles |
|------------|-----------|-------|
""" + "\n".join(
            f"| {d['name']} | {d['head_count']} | Junior, Senior, Manager, Director |"
            for d in p["departments"]
        ) + f"""

## Recruitment Activity (Q4 2025)
- Job offers made: **11**
- Offers accepted: **8** (72.7% acceptance rate)
- Average time-to-hire: **28 days**
- Open vacancies at quarter end: **6**

## Employee Relations
- Grievances raised: **2** (both resolved informally)
- Disciplinary cases: **1** (outcome: written warning)
- Exit interviews conducted: **3**

## Probation Completions
**9 employees** successfully completed their {p['policy_rules']['probation_months']}-month probationary period in Q4 2025 and have transitioned to permanent status.

## Annual Performance Reviews
The Q4 performance review cycle was completed on 14 December 2025.
- **87%** of employees received a rating of "Meets Expectations" or above
- **11%** identified for development plans
- **2%** on performance improvement plans

## Annual Leave
Average leave taken in FY2025: **{p['policy_rules']['annual_leave_days'] - 3} days** per employee (entitlement: {p['policy_rules']['annual_leave_days']} days). Carried-over balance to 2026: average 1.8 days.

## Q1 2026 Priorities
1. Complete 6 outstanding recruitment processes
2. Launch the updated Code of Conduct training module
3. Conduct the H1 2026 salary benchmarking exercise
"""
    )


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════


def main() -> None:
    print("=" * 60)
    print("Generating synthetic documents...")
    print("=" * 60)

    p = load_profile()

    print("\n  HR Policies:")
    write_doc("hr_policy_annual_leave.md", generate_annual_leave_policy(p))
    write_doc("hr_policy_overtime.md", generate_overtime_policy(p))
    write_doc("hr_policy_expenses.md", generate_expense_policy(p))
    write_doc("hr_policy_procurement.md", generate_procurement_policy(p))
    write_doc("hr_policy_code_of_conduct.md", generate_code_of_conduct(p))
    write_doc("hr_policy_remote_work.md", generate_remote_work_policy(p))

    print("\n  Contract Templates:")
    write_doc("contract_template_fixed_price.md", generate_fixed_price_contract_template(p))
    write_doc("contract_template_framework.md", generate_framework_agreement_template(p))

    print("\n  Annual Reports:")
    for year in [2023, 2024, 2025]:
        write_doc(f"annual_report_{year}.md", generate_annual_report(p, year))

    print("\n  Department Reports:")
    write_doc("dept_report_procurement_q4_2025.md", generate_procurement_dept_report(p))
    write_doc("dept_report_finance_q4_2025.md", generate_finance_dept_report(p))
    write_doc("dept_report_hr_q4_2025.md", generate_hr_dept_report(p))

    # Count files
    total = len(list(OUTPUT_DIR.glob("*.md")))
    print(f"\n{'=' * 60}")
    print(f"✅ {total} synthetic documents written to data/documents/synthetic/")
    print(f"{'=' * 60}")
    print(f"\n  Run next: uv run python scripts/ingest_documents.py")


if __name__ == "__main__":
    main()
