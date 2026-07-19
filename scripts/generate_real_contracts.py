"""Generate long-form realistic contract PDFs for the real/ document directory.

These replace the CUAD downloads. They are longer and more realistic than the
contract templates in synthetic/, and are generated WITHOUT YAML frontmatter to
simulate the behaviour of real externally-sourced documents.

The ingest_documents.py REAL_DOC_OVERRIDES dict provides their metadata.

Usage:
    uv run python scripts/generate_real_contracts.py
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "data" / "documents" / "real"
PROFILE_PATH = ROOT / "data" / "company_profile.json"


def load_profile() -> dict:
    with open(PROFILE_PATH, encoding="utf-8") as f:
        return json.load(f)


def write_doc(filename: str, content: str) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / filename
    path.write_text(content, encoding="utf-8")
    print(f"  ✓ {filename} ({len(content):,} chars)")


# ══════════════════════════════════════════════════════════════════════════
# Contract 1 — IT Services Agreement (long-form, clause-numbered)
# ══════════════════════════════════════════════════════════════════════════

def generate_it_services_agreement(p: dict) -> str:
    company = p["company"]["name"]
    rules = p["policy_rules"]
    return f"""IT SERVICES AGREEMENT

This IT Services Agreement ("Agreement") is entered into as of 1 April 2024 ("Effective Date") by and between:

{company} Ltd., a company incorporated and registered in England and Wales with company number 11847320, whose registered office is at 22 King Street, London, EC2V 8BB ("Client"); and

Vertex Systems Ltd., a company incorporated and registered in England and Wales with company number 09341267, whose registered office is at 45 Canary Wharf, London, E14 5AB ("Supplier").

RECITALS

WHEREAS, Client desires to obtain certain IT services from Supplier; and
WHEREAS, Supplier desires to provide such services to Client on the terms and conditions set forth herein;

NOW, THEREFORE, in consideration of the mutual covenants and agreements hereinafter set forth, the parties agree as follows:

1. DEFINITIONS

1.1 "Affiliate" means, with respect to any party, any entity that directly or indirectly controls, is controlled by, or is under common control with that party.

1.2 "Authorised Users" means those employees, agents and independent contractors of Client who are authorised by Client to access and use the Services.

1.3 "Change Order" means a written modification to this Agreement or any Statement of Work, executed by both parties.

1.4 "Confidential Information" means any information disclosed by either party to the other party that is designated as confidential or that reasonably should be understood to be confidential given the nature of the information and the circumstances of disclosure. Confidential Information includes, without limitation, business plans, technical data, trade secrets, client data, pricing information, financial projections, and personnel information.

1.5 "Data" means all data, content, and information inputted by Client or on Client's behalf into the Services.

1.6 "Documentation" means operator and user manuals, training materials, and all other materials supplied by Supplier relating to the Services.

1.7 "Intellectual Property Rights" means all patents, rights to inventions, utility models, copyright and related rights, trademarks, service marks, trade, business and domain names, rights in trade dress or get-up, rights in goodwill or to sue for passing off, unfair competition rights, rights in designs, rights in computer software, database rights, semi-conductor topography rights, moral rights, rights in confidential information (including know-how and trade secrets) and any other intellectual property rights, in each case whether registered or unregistered, and including all applications for and renewals or extensions of such rights, and all similar or equivalent rights or forms of protection in any part of the world.

1.8 "Services" means the IT services described in Schedule 1 (Services Description).

1.9 "Service Levels" means the service level standards set out in Schedule 2 (Service Level Agreement).

1.10 "Statement of Work" or "SOW" means a document executed by both parties specifying particular project requirements, deliverables, timelines, and pricing.

1.11 "Term" means the period commencing on the Effective Date and continuing until terminated in accordance with Clause 14.

2. SERVICES

2.1 Provision of Services. Subject to the terms and conditions of this Agreement, Supplier shall provide the Services to Client during the Term. Supplier shall perform the Services:
    (a) in a professional and workmanlike manner;
    (b) using personnel of required skill, experience, and qualifications;
    (c) in accordance with the Documentation and Service Levels;
    (d) in compliance with all applicable laws and regulations; and
    (e) in accordance with generally accepted industry standards for comparable services.

2.2 Statements of Work. The parties may, from time to time, execute Statements of Work for specific projects or engagements. Each SOW shall incorporate the terms and conditions of this Agreement. In the event of any conflict between an SOW and this Agreement, the terms of the SOW shall prevail with respect to the specific project unless otherwise stated.

2.3 Changes to Services. Either party may request changes to the Services. All changes must be documented in a Change Order signed by authorised representatives of both parties. Supplier shall not implement any changes to the Services without a signed Change Order. Supplier shall, within ten (10) business days of receiving a change request, provide a written assessment of the impact of the proposed change on the Services, pricing, and schedule.

2.4 Subcontractors. Supplier may not subcontract any part of the Services without Client's prior written consent, such consent not to be unreasonably withheld. Supplier shall remain responsible for all services performed by its subcontractors.

3. CLIENT OBLIGATIONS

3.1 Client shall:
    (a) provide Supplier with access to Client's premises, systems, and networks as reasonably required by Supplier to perform the Services;
    (b) provide Supplier with all information, data, and documentation reasonably required to perform the Services;
    (c) appoint a suitably qualified Client representative to liaise with Supplier;
    (d) ensure that Authorised Users comply with the terms of this Agreement; and
    (e) obtain and maintain all licences, permissions, and consents necessary for Supplier to perform the Services.

3.2 Client acknowledges that Supplier's ability to provide the Services in accordance with the Service Levels is dependent on Client fulfilling its obligations under this Agreement. Where Client fails to fulfil such obligations, Supplier shall be relieved of its obligation to meet the relevant Service Levels to the extent such failure directly causes the non-compliance.

4. FEES AND PAYMENT

4.1 Fees. Client shall pay Supplier the fees set out in Schedule 3 (Pricing) in consideration for the Services ("Fees"). Fees are exclusive of applicable value added tax (VAT), which shall be payable by Client at the prevailing rate.

4.2 Invoicing. Supplier shall invoice Client monthly in arrears for Services performed during the preceding calendar month, unless otherwise agreed in a SOW. All invoices shall include sufficient detail to allow Client to verify the accuracy of the invoice.

4.3 Payment Terms. Client shall pay each undisputed invoice within {rules['vendor_payment_terms_days']} days of the invoice date. Payment shall be made by bank transfer to the account designated by Supplier.

4.4 Late Payment. Without prejudice to any other right or remedy it may have, Supplier reserves the right to charge interest on any overdue amounts at the rate of 8% per annum above the Bank of England base rate, accruing daily from the due date until payment is actually received.

4.5 Disputed Invoices. If Client in good faith disputes any invoice, Client shall notify Supplier in writing within 14 days of receipt of the invoice, setting out the reasons for the dispute and the disputed amount. The parties shall use good faith efforts to resolve the dispute within 30 days. Client shall not withhold payment of the undisputed portion of any invoice.

4.6 Expenses. Supplier shall obtain Client's prior written approval for any expenses that individually exceed £{rules['expense_approval_threshold']}. Pre-approved expenses shall be reimbursed by Client at cost against submission of valid receipts.

5. INTELLECTUAL PROPERTY

5.1 Client Data. Client shall retain all right, title, and interest in and to the Data. Supplier shall have no right to use, copy, reproduce, or disclose Client Data for any purpose other than providing the Services.

5.2 Pre-Existing IP. Each party shall retain all right, title, and interest in its pre-existing Intellectual Property Rights. Nothing in this Agreement transfers any ownership interest in either party's pre-existing Intellectual Property Rights.

5.3 Deliverables. Subject to full payment of all applicable Fees, Supplier hereby assigns to Client all Intellectual Property Rights in any bespoke deliverables specifically created for Client under a SOW ("Bespoke Deliverables"). This assignment includes all present and future Intellectual Property Rights in the Bespoke Deliverables.

5.4 Licence. Client grants Supplier a limited, non-exclusive, non-transferable licence to use Client's Intellectual Property Rights solely to the extent necessary to provide the Services during the Term.

6. DATA PROTECTION

6.1 Each party shall comply with all applicable data protection legislation, including the UK General Data Protection Regulation (UK GDPR) and the Data Protection Act 2018.

6.2 To the extent that Supplier processes personal data on behalf of Client in connection with the Services, Supplier acts as a data processor and Client acts as a data controller.

6.3 Supplier shall:
    (a) process Client personal data only on Client's documented instructions, unless required to do so by applicable law;
    (b) ensure that persons authorised to process Client personal data are subject to appropriate confidentiality obligations;
    (c) implement appropriate technical and organisational measures to protect Client personal data against unauthorised or unlawful processing and accidental loss, destruction, or damage;
    (d) not engage a sub-processor without Client's prior specific or general written authorisation;
    (e) assist Client in fulfilling its obligations to respond to requests by data subjects to exercise their rights;
    (f) notify Client without undue delay (and in any event within 48 hours) of becoming aware of a personal data breach; and
    (g) on termination of this Agreement, at Client's choice, delete or return all personal data, and delete existing copies unless applicable law requires further retention.

7. CONFIDENTIALITY

7.1 Each party (as receiving party) shall hold the other party's Confidential Information in confidence and not disclose it to any third party without the disclosing party's prior written consent, except as required by law or to the receiving party's professional advisors who are bound by confidentiality obligations no less protective than those in this Agreement.

7.2 Each party may use the other party's Confidential Information only for the purposes of performing its obligations or exercising its rights under this Agreement.

7.3 The obligations in this Clause 7 shall survive for a period of five (5) years after the termination or expiry of this Agreement.

8. REPRESENTATIONS AND WARRANTIES

8.1 Each party represents and warrants that:
    (a) it has full power and authority to enter into and perform this Agreement;
    (b) this Agreement is a legal, valid, and binding obligation of such party; and
    (c) entering into this Agreement does not violate any other agreement to which it is a party.

8.2 Supplier additionally represents and warrants that:
    (a) the Services shall be performed by suitably qualified and experienced personnel;
    (b) the Services shall conform to the Service Levels;
    (c) to the best of Supplier's knowledge, the Services do not infringe the Intellectual Property Rights of any third party; and
    (d) Supplier shall comply with all applicable laws and regulations in performing the Services, including all applicable anti-bribery and anti-corruption laws.

9. LIMITATION OF LIABILITY

9.1 Nothing in this Agreement shall limit or exclude either party's liability for:
    (a) death or personal injury caused by its negligence;
    (b) fraud or fraudulent misrepresentation;
    (c) any liability that cannot be limited or excluded by applicable law.

9.2 Subject to Clause 9.1, neither party shall be liable to the other for any:
    (a) loss of profits;
    (b) loss of revenue;
    (c) loss of business;
    (d) loss of anticipated savings;
    (e) loss or corruption of data; or
    (f) indirect, special, or consequential losses.

9.3 Subject to Clauses 9.1 and 9.2, each party's total aggregate liability in any twelve-month period shall not exceed an amount equal to 100% of the Fees paid or payable by Client under this Agreement in the twelve months preceding the event giving rise to liability.

10. INDEMNIFICATION

10.1 Each party ("Indemnifying Party") shall defend, indemnify, and hold harmless the other party and its officers, directors, employees, agents, and successors ("Indemnified Party") from and against any claims, damages, liabilities, costs, and expenses (including reasonable legal fees) arising from:
    (a) any breach of this Agreement by the Indemnifying Party; or
    (b) the Indemnifying Party's gross negligence or wilful misconduct.

10.2 Supplier shall additionally indemnify Client against any claims that the Services infringe the Intellectual Property Rights of a third party, provided Client promptly notifies Supplier of such claim.

11. FORCE MAJEURE

11.1 Neither party shall be in breach of this Agreement or liable for delay in performing, or failure to perform, any of its obligations under this Agreement if such delay or failure results from events, circumstances, or causes beyond its reasonable control ("Force Majeure Event"), including but not limited to acts of God, war, terrorism, pandemic, governmental action, or failure of utility services.

11.2 If a Force Majeure Event continues for more than sixty (60) consecutive days, either party may terminate this Agreement by giving thirty (30) days' written notice.

12. ANTI-BRIBERY

12.1 Each party shall:
    (a) comply with all applicable laws, statutes, regulations, and codes relating to anti-bribery and anti-corruption, including the Bribery Act 2010;
    (b) not engage in any activity, practice, or conduct which would constitute an offence under the Bribery Act 2010;
    (c) have and maintain in place adequate procedures to prevent bribery and corruption; and
    (d) promptly report to the other party any request or demand for any undue financial or other advantage received in connection with this Agreement.

13. AUDIT

13.1 Client shall have the right, on not less than 10 business days' written notice, and no more than once per calendar year, to audit Supplier's records relating to this Agreement for the purpose of verifying Supplier's compliance with its obligations hereunder, including its data protection and information security obligations. Client may engage an independent auditor for this purpose, subject to such auditor executing a confidentiality agreement reasonably acceptable to Supplier.

14. TERM AND TERMINATION

14.1 This Agreement shall commence on the Effective Date and shall continue for an initial term of three (3) years ("Initial Term"), unless earlier terminated.

14.2 Following the Initial Term, this Agreement shall automatically renew for successive one-year periods unless either party gives written notice of non-renewal at least {rules['contract_renewal_notice_days']} days before the end of the then-current term.

14.3 Either party may terminate this Agreement immediately on written notice if the other party:
    (a) commits a material breach of this Agreement which is incapable of remedy;
    (b) commits a material breach of this Agreement which is capable of remedy and fails to remedy such breach within thirty (30) days of receiving written notice requiring it to do so;
    (c) becomes insolvent, enters administration or receivership, or makes any arrangement with its creditors; or
    (d) undergoes a change of control.

14.4 Client may terminate this Agreement or any SOW for convenience by giving Supplier sixty (60) days' written notice.

15. EFFECTS OF TERMINATION

15.1 Upon termination or expiry of this Agreement for any reason:
    (a) each party shall promptly return or destroy all Confidential Information of the other party;
    (b) Supplier shall cease to provide the Services;
    (c) all fees accrued and payable up to the date of termination shall become immediately due; and
    (d) Supplier shall provide Client with reasonable transition assistance for a period of up to ninety (90) days at Client's written request.

15.2 Any provisions of this Agreement that by their nature should survive termination shall survive, including Clauses 5, 6, 7, 9, 10, and 15.

16. DISPUTE RESOLUTION

16.1 The parties shall attempt to resolve any dispute arising out of or in connection with this Agreement through good faith negotiations between senior representatives of each party.

16.2 If the dispute is not resolved within thirty (30) days of written notice of the dispute, either party may refer the dispute to mediation under the CEDR Model Mediation Procedure.

16.3 If mediation is unsuccessful within sixty (60) days, the dispute shall be referred to the exclusive jurisdiction of the English courts.

17. GENERAL

17.1 Governing Law. This Agreement and any dispute or claim (including non-contractual disputes or claims) arising out of or in connection with it shall be governed by and construed in accordance with the law of England and Wales.

17.2 Jurisdiction. Each party irrevocably agrees that the courts of England and Wales shall have exclusive jurisdiction to settle any dispute or claim arising out of or in connection with this Agreement.

17.3 Entire Agreement. This Agreement constitutes the entire agreement between the parties and supersedes and extinguishes all previous agreements, promises, assurances, warranties, representations, and understandings between them, whether written or oral.

17.4 Variation. No variation of this Agreement shall be effective unless it is in writing and signed by the parties (or their authorised representatives).

17.5 Waiver. No failure or delay by a party to exercise any right or remedy provided under this Agreement or by law shall constitute a waiver of that right or remedy.

17.6 Notices. Any notice required to be given under this Agreement shall be in writing and delivered by hand, sent by pre-paid first-class post, or sent by email with read receipt to the addresses set out in Schedule 4.

17.7 Counterparts. This Agreement may be signed in any number of counterparts, each of which shall be an original and all of which together shall form one and the same instrument.

SCHEDULE 1 — SERVICES DESCRIPTION

The Supplier shall provide the following IT services to the Client:

1. INFRASTRUCTURE MANAGEMENT
1.1 Cloud Infrastructure: Manage and optimise Client's cloud infrastructure on Microsoft Azure, including virtual machines, storage, networking, and security configurations.
1.2 Server Management: Proactive monitoring and management of Client's on-premises servers, including patching, updates, and performance optimisation.
1.3 Network Management: Management of Client's corporate network, including firewall configuration, VPN management, and network performance monitoring.

2. HELPDESK AND SUPPORT
2.1 Service Desk: Provide a single point of contact service desk available Monday to Friday, 08:00-18:00 UK time, excluding UK public holidays.
2.2 Incident Management: Classify, prioritise, and resolve incidents in accordance with the Service Levels set out in Schedule 2.
2.3 Problem Management: Identify root causes of recurring incidents and implement permanent fixes.

3. CYBER SECURITY
3.1 Security Monitoring: Continuous monitoring of Client's systems and networks for security threats using a Security Information and Event Management (SIEM) platform.
3.2 Vulnerability Management: Regular vulnerability assessments and penetration testing, with remediation of identified vulnerabilities.
3.3 Security Awareness: Quarterly security awareness training for Client employees.
3.4 Incident Response: Respond to and remediate security incidents in accordance with Client's incident response plan.

4. PROCUREMENT AND ASSET MANAGEMENT
4.1 IT Procurement: Source and procure IT equipment and software licences on Client's behalf within Client-approved budgets and the purchase order limits specified in Client's procurement policy.
4.2 Asset Management: Maintain an accurate register of all IT assets, including hardware and software licences.
4.3 Supplier Management: Manage relationships with Client's IT vendors and sub-suppliers.

SCHEDULE 2 — SERVICE LEVEL AGREEMENT

PRIORITY CLASSIFICATION AND RESPONSE TIMES

| Priority | Definition | Response Time | Resolution Target |
|----------|-----------|---------------|-------------------|
| P1 Critical | Complete loss of service or data affecting all users | 15 minutes | 4 hours |
| P2 High | Significant service degradation affecting multiple users | 1 hour | 8 hours |
| P3 Medium | Minor service degradation affecting individual users | 4 hours | 24 hours |
| P4 Low | Request for information or minor enhancements | 1 business day | 5 business days |

AVAILABILITY TARGETS
- Cloud Infrastructure Availability: 99.9% per calendar month
- Network Availability: 99.5% per calendar month
- Service Desk Response: 95% of calls answered within 30 seconds

SERVICE CREDITS
If Supplier fails to meet the availability targets in any calendar month, Client shall be entitled to service credits as follows:
- Availability 99.0% - 99.8%: 5% credit on monthly fee
- Availability 98.0% - 98.9%: 10% credit on monthly fee
- Availability below 98.0%: 20% credit on monthly fee

SCHEDULE 3 — PRICING

| Service Component | Monthly Fee (excl. VAT) |
|-------------------|------------------------|
| Infrastructure Management | £8,500 |
| Helpdesk and Support (up to 200 tickets/month) | £4,200 |
| Cyber Security Monitoring | £3,800 |
| Asset Management | £1,200 |
| **Total Monthly Fee** | **£17,700** |

Additional tickets beyond 200 per month: £25 per ticket
On-site visits (when required): £750 per day plus travel expenses

SCHEDULE 4 — NOTICES

Client notice address:
{company} Ltd.
22 King Street, London, EC2V 8BB
For the attention of: Head of Technology
Email: tech@aegisprocurement.co.uk

Supplier notice address:
Vertex Systems Ltd.
45 Canary Wharf, London, E14 5AB
For the attention of: Account Manager
Email: accounts@vertexsystems.co.uk

IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first written above.

For and on behalf of {company} Ltd.:
Name: _________________________
Title: Director
Date: 1 April 2024

For and on behalf of Vertex Systems Ltd.:
Name: _________________________
Title: Managing Director
Date: 1 April 2024
"""


# ══════════════════════════════════════════════════════════════════════════
# Contract 2 — Professional Services Master Agreement
# ══════════════════════════════════════════════════════════════════════════

def generate_professional_services_agreement(p: dict) -> str:
    company = p["company"]["name"]
    rules = p["policy_rules"]
    return f"""PROFESSIONAL SERVICES MASTER AGREEMENT

This Professional Services Master Agreement ("Agreement") is made and entered into as of 1 June 2024 ("Effective Date") between:

{company} Ltd., with registered office at 22 King Street, London, EC2V 8BB ("Client"); and

Atlas Consulting Group Ltd., with registered office at 1 Moorgate, London, EC2R 6JH ("Consultant").

1. SCOPE OF AGREEMENT

1.1 This Agreement establishes the general terms and conditions under which Consultant will provide professional consulting services to Client. Specific engagements shall be governed by individual Statements of Work entered into pursuant to this Agreement.

1.2 This Agreement does not commit Client to purchase any minimum volume of services. Client shall only be obligated to pay for services actually performed pursuant to executed Statements of Work.

2. PROFESSIONAL SERVICES

2.1 Consultant shall perform the professional services specified in each Statement of Work ("Services"), including:
    (a) Strategic procurement advisory
    (b) Supplier market analysis and benchmarking
    (c) Contract negotiation support
    (d) Procurement process improvement
    (e) Spend analysis and category management
    (f) Vendor due diligence

2.2 Consultant shall assign appropriately qualified and experienced personnel to perform the Services. Client may reasonably request replacement of any Consultant personnel assigned to Client engagements.

2.3 Key Personnel identified in a Statement of Work may not be replaced without Client's prior written consent, not to be unreasonably withheld.

3. STATEMENTS OF WORK

3.1 Each Statement of Work shall, at minimum, include:
    (a) Description of the Services to be performed
    (b) Deliverables and acceptance criteria
    (c) Timeline and milestones
    (d) Fees and payment schedule
    (e) Names of key personnel
    (f) Any applicable special terms

3.2 Statements of Work shall be effective upon execution by authorised representatives of both parties.

3.3 Changes to Statements of Work require a Change Order executed by both parties.

4. FEES AND PAYMENT

4.1 Daily Rates. Consultant shall charge Client for Services at the daily rates specified in each Statement of Work. Current standard daily rates are:

    | Grade | Daily Rate (excl. VAT) |
    |-------|----------------------|
    | Partner | £2,400 |
    | Director | £1,800 |
    | Manager | £1,200 |
    | Senior Consultant | £850 |
    | Consultant | £650 |

4.2 Expenses. Reasonable expenses incurred in connection with the Services shall be reimbursed at cost, provided they:
    (a) are pre-approved by Client for amounts exceeding £{rules['expense_approval_threshold']};
    (b) are supported by valid receipts; and
    (c) comply with Client's expense reimbursement policy.

4.3 Invoicing and Payment. Consultant shall invoice Client monthly for Services performed in the preceding month. Payment is due within {rules['vendor_payment_terms_days']} days of invoice date.

5. DELIVERABLES AND ACCEPTANCE

5.1 For each deliverable specified in a Statement of Work, Client shall have fifteen (15) business days following delivery to review and either:
    (a) accept the deliverable in writing; or
    (b) provide Consultant with written notice specifying any deficiencies.

5.2 If Client provides notice of deficiencies, Consultant shall remedy them within the time agreed in the relevant SOW and resubmit the deliverable. The acceptance process shall then recommence.

5.3 A deliverable shall be deemed accepted if Client does not provide written notice of deficiencies within the review period.

6. CONFIDENTIALITY AND NON-DISCLOSURE

6.1 "Confidential Information" means any non-public information of either party that is identified as confidential or that a reasonable person would understand to be confidential in the context of the relationship.

6.2 Each party shall maintain the confidentiality of the other party's Confidential Information and shall not disclose it to any third party without prior written consent, except:
    (a) to its employees and contractors who need to know such information and are bound by confidentiality obligations at least as protective as those herein; or
    (b) as required by applicable law or regulation.

6.3 Consultant shall not use Client's Confidential Information for any purpose other than performing the Services.

6.4 These confidentiality obligations shall survive termination for five (5) years.

7. NON-SOLICITATION

7.1 During the Term and for twelve (12) months thereafter, neither party shall, without the other party's prior written consent, directly or indirectly solicit for employment any personnel of the other party who was involved in the performance or receipt of Services.

7.2 A general advertisement for employment not specifically targeting the other party's personnel shall not constitute a breach of this Clause.

8. INTELLECTUAL PROPERTY AND WORK PRODUCT

8.1 All work product, reports, analyses, and other materials specifically created by Consultant for Client under a Statement of Work ("Work Product") shall, upon full payment of all applicable fees, be owned by Client.

8.2 Consultant hereby assigns to Client all Intellectual Property Rights in the Work Product, effective upon full payment.

8.3 Notwithstanding the foregoing, Consultant shall retain ownership of its pre-existing methodologies, frameworks, tools, and know-how ("Consultant Background IP"), and is granted a licence to use Client Work Product solely to the extent embedded in such Consultant Background IP.

9. DATA PROTECTION

9.1 Each party shall comply with the UK GDPR and all applicable data protection legislation.

9.2 Where Consultant processes personal data on Client's behalf, the Data Processing Addendum appended as Schedule A shall apply.

10. COMPLIANCE

10.1 Consultant shall comply with all applicable laws and regulations in performing the Services, including:
    (a) the Bribery Act 2010;
    (b) the Modern Slavery Act 2015;
    (c) UK data protection legislation; and
    (d) health and safety legislation.

10.2 Consultant shall maintain adequate procedures to prevent bribery and corruption and shall procure that its subcontractors do likewise.

11. INSURANCE

11.1 Consultant shall maintain throughout the Term:
    (a) Professional Indemnity insurance of not less than £2,000,000 per claim;
    (b) Public Liability insurance of not less than £5,000,000; and
    (c) Employer's Liability insurance as required by law.

11.2 Consultant shall provide evidence of such insurance upon Client's written request.

12. LIMITATION OF LIABILITY

12.1 Subject to Clause 12.2, each party's total liability shall not exceed £500,000 or the total Fees paid in the twelve months preceding the relevant claim, whichever is greater.

12.2 Neither party shall be liable for indirect or consequential losses.

12.3 Nothing in this Clause limits liability for fraud, wilful misconduct, death or personal injury, or any other liability that cannot be limited by law.

13. TERM AND TERMINATION

13.1 This Agreement shall commence on the Effective Date and continue until terminated.

13.2 Either party may terminate this Agreement for convenience by giving sixty (60) days' written notice.

13.3 Either party may terminate this Agreement immediately upon written notice for the other party's material breach not remedied within thirty (30) days of written notice.

14. GOVERNING LAW

This Agreement is governed by the laws of England and Wales. The parties submit to the exclusive jurisdiction of the English courts.

IN WITNESS WHEREOF, the parties have caused this Agreement to be executed by their duly authorised representatives.

{company} Ltd.:
Signature: _________________________
Name: ___________________________
Title: Director of Procurement
Date: 1 June 2024

Atlas Consulting Group Ltd.:
Signature: _________________________
Name: ___________________________
Title: Managing Partner
Date: 1 June 2024

SCHEDULE A — DATA PROCESSING ADDENDUM

This Data Processing Addendum ("DPA") forms part of the Professional Services Master Agreement.

1. Scope. This DPA applies where Consultant processes personal data on behalf of Client in connection with the Services.

2. Definitions. Terms used in this DPA have the meanings given in the UK GDPR.

3. Processing Instructions. Consultant shall process personal data only on Client's documented instructions and shall promptly notify Client if it considers any instruction to be unlawful.

4. Sub-processing. Consultant shall not engage sub-processors without Client's prior written consent. A list of approved sub-processors is attached as Exhibit A.

5. Security. Consultant shall implement appropriate technical and organisational measures to protect personal data against unauthorised or unlawful processing and accidental loss, including:
    (a) encryption of personal data in transit and at rest;
    (b) access controls and user authentication;
    (c) regular security assessments; and
    (d) staff confidentiality and data protection training.

6. Data Breach Notification. Consultant shall notify Client without undue delay (and no later than 48 hours) after becoming aware of a personal data breach, providing all available information about the breach.

7. Data Subject Rights. Consultant shall assist Client in fulfilling data subject rights requests received in connection with Client's data.

8. Return and Deletion. Upon termination of the Agreement, Consultant shall, at Client's choice, return or securely delete all personal data.
"""


# ══════════════════════════════════════════════════════════════════════════
# Contract 3 — Facilities Management Services Agreement
# ══════════════════════════════════════════════════════════════════════════

def generate_facilities_management_agreement(p: dict) -> str:
    company = p["company"]["name"]
    rules = p["policy_rules"]
    return f"""FACILITIES MANAGEMENT SERVICES AGREEMENT

THIS AGREEMENT is made on 1 March 2024

PARTIES:
(1) {company} Ltd. ("Client"), incorporated in England and Wales; and
(2) Ironbridge Facilities Group Ltd. ("FM Provider"), incorporated in England and Wales.

BACKGROUND

A. Client requires the management and maintenance of its office premises at 22 King Street, London, EC2V 8BB and such other premises as the parties may agree in writing from time to time ("Premises").

B. FM Provider has agreed to provide facilities management services in respect of the Premises on the terms set out in this Agreement.

IT IS AGREED as follows:

PART A — GENERAL TERMS

1. DEFINITIONS AND INTERPRETATION

In this Agreement, unless the context requires otherwise:

"Annual Report" means the report to be prepared by FM Provider each April containing details of Services delivered, performance against KPIs, expenditure against budget, and recommendations for the forthcoming contract year.

"Business Day" means a day other than Saturday, Sunday, or a public holiday in England and Wales.

"Contract Year" means each successive twelve-month period commencing on the Effective Date (or its anniversary).

"CAFM System" means the computer-aided facilities management system to be used by FM Provider to manage work orders, assets, and planned preventative maintenance.

"Critical System" means any system or equipment identified as critical in Schedule 3, including HVAC, electrical supply, and data centre cooling.

"Effective Date" means 1 March 2024.

"Emergency" means a situation requiring immediate action to protect life, prevent injury, or prevent significant damage to property or systems.

"FM Manager" means the FM Provider's representative with day-to-day responsibility for managing the Services.

"Hard Services" means maintenance and management of the building fabric and building services, as described in Schedule 1 Part A.

"Planned Preventative Maintenance" or "PPM" means the scheduled programme of inspection, testing, and maintenance activities set out in Schedule 2.

"Reactive Maintenance" means unplanned maintenance and repair work arising from breakdowns, defects, or other unexpected events.

"Soft Services" means cleaning, security, reception, post room, and related services as described in Schedule 1 Part B.

2. SERVICES

2.1 FM Provider shall provide the services described in Schedule 1 ("Services") at the Premises from the Effective Date.

2.2 FM Provider shall provide the Services:
    (a) with all reasonable skill, care, and diligence;
    (b) using appropriately qualified, experienced, and vetted personnel;
    (c) in compliance with all applicable legislation, including the Health and Safety at Work Act 1974, the Electricity at Work Regulations 1989, the Gas Safety (Installation and Use) Regulations 1998, and all applicable fire safety legislation;
    (d) in accordance with the Key Performance Indicators ("KPIs") set out in Schedule 4;
    (e) in accordance with all relevant British Standards, industry codes of practice, and manufacturer recommendations; and
    (f) in a manner that minimises disruption to Client's business operations.

2.3 FM Provider shall appoint an FM Manager who shall be available during normal business hours (08:00-18:00 Monday to Friday) and reachable by telephone outside of normal business hours for Emergencies.

2.4 FM Provider shall maintain a CAFM System recording all planned and reactive maintenance activities, asset information, and compliance documentation. Client shall have read access to the CAFM System at all times.

3. PLANNED PREVENTATIVE MAINTENANCE

3.1 FM Provider shall carry out PPM in accordance with the programme set out in Schedule 2, which has been prepared to comply with statutory requirements and manufacturers' recommendations.

3.2 FM Provider shall update and maintain the PPM programme throughout the Term. Proposed changes to the PPM programme must be approved by Client in writing.

3.3 FM Provider shall provide Client with monthly PPM compliance reports showing completion rates against the programme.

4. REACTIVE MAINTENANCE AND RESPONSE TIMES

4.1 FM Provider shall respond to Reactive Maintenance requests in accordance with the following response time standards:

    | Priority | Description | Response Time | Completion Target |
    |----------|-------------|---------------|-------------------|
    | Emergency | Immediate threat to life or property | Attend within 1 hour | Make safe within 4 hours |
    | Urgent | Critical system failure affecting operations | Attend within 4 hours | Restore within 8 hours |
    | Priority | Non-critical failure causing inconvenience | Attend next Business Day | Complete within 3 Business Days |
    | Routine | Minor defect, no immediate operational impact | Within 5 Business Days | Within 15 Business Days |

4.2 FM Provider shall operate a helpdesk for reporting Reactive Maintenance requirements, available 24 hours a day, 7 days a week.

5. FEES AND PAYMENT

5.1 Management Fee. In consideration of the Services, Client shall pay FM Provider a monthly management fee as set out in Schedule 5 ("Management Fee"). The Management Fee is payable in advance on the first Business Day of each calendar month.

5.2 Works Budget. In addition to the Management Fee, Client shall provide FM Provider with an annual works budget for Reactive Maintenance and minor works as set out in Schedule 5. FM Provider shall manage expenditure against this budget and obtain Client's approval for individual items exceeding £{rules['max_purchase_order_senior']:,}.

5.3 Invoicing. FM Provider shall invoice Client monthly. Invoices shall include:
    (a) the monthly Management Fee;
    (b) a reconciliation of the works budget; and
    (c) details of any additional approved expenditure.

5.4 Payment Terms. Client shall pay undisputed invoices within {rules['vendor_payment_terms_days']} days of the invoice date.

6. PERFORMANCE AND KPIs

6.1 FM Provider's performance shall be measured against the KPIs set out in Schedule 4.

6.2 The parties shall hold monthly performance review meetings to review performance against KPIs, review outstanding and planned works, and address any issues.

6.3 FM Provider shall prepare a quarterly performance report and an Annual Report.

6.4 If FM Provider fails to achieve the minimum performance threshold for any KPI in two consecutive months, Client may serve a Performance Improvement Notice requiring FM Provider to prepare and implement a corrective action plan within twenty (20) Business Days.

6.5 Service Credits. Where FM Provider fails to meet the response times set out in Clause 4.1 on more than 5% of occasions in any calendar month, Client shall be entitled to a service credit of 2% of the Management Fee for that month for each 1% of occasions above 5%.

7. SUPPLY CHAIN

7.1 FM Provider may use sub-contractors to deliver elements of the Services, provided that:
    (a) FM Provider notifies Client of all sub-contractors used;
    (b) all sub-contractors are appropriately qualified, insured, and vetted;
    (c) FM Provider remains fully responsible for the acts and omissions of its sub-contractors; and
    (d) sub-contractors comply with FM Provider's obligations under this Agreement.

7.2 FM Provider shall not change any sub-contractor identified as "key" in Schedule 6 without Client's prior written consent.

8. HEALTH, SAFETY, AND ENVIRONMENT

8.1 FM Provider shall be responsible for health and safety management at the Premises in connection with the Services, including:
    (a) preparation and maintenance of risk assessments and method statements for all activities;
    (b) provision of appropriately trained and qualified operatives;
    (c) management of contractor inductions and permits to work;
    (d) maintenance of statutory compliance records; and
    (e) reporting of accidents and near misses to Client.

8.2 FM Provider shall have a documented Environmental Management System and shall implement reasonable measures to reduce the environmental impact of the Services, including waste minimisation and energy efficiency initiatives.

9. TERM AND TERMINATION

9.1 This Agreement shall commence on the Effective Date and continue for an initial period of three (3) years ("Initial Term").

9.2 Following the Initial Term, this Agreement shall continue on a rolling annual basis unless either party gives not less than {rules['contract_renewal_notice_days']} days' written notice of termination prior to the expiry of the then-current year.

9.3 Either party may terminate this Agreement immediately on written notice if the other party is in material breach and fails to remedy such breach within thirty (30) days of written notice.

9.4 Client may terminate this Agreement for convenience on not less than ninety (90) days' written notice.

10. GOVERNING LAW

This Agreement is governed by the law of England and Wales.

SCHEDULE 1 — SERVICES DESCRIPTION

PART A — HARD SERVICES
1. Mechanical, Electrical & Plumbing (MEP) maintenance
2. HVAC servicing and maintenance
3. Lifts and escalators maintenance
4. Fire protection systems (alarms, sprinklers, suppression)
5. Building Management System (BMS) operation and monitoring
6. Lightning protection systems
7. Roof and building fabric maintenance
8. Plumbing and drainage maintenance

PART B — SOFT SERVICES
1. Office cleaning (daily)
2. Window cleaning (quarterly external; monthly internal)
3. Waste management and recycling
4. Reception and visitor management
5. Post room services
6. Security (CCTV monitoring, access control management)
7. Pest control
8. Grounds maintenance (monthly)
9. Catering facilities management

SCHEDULE 4 — KEY PERFORMANCE INDICATORS

| KPI | Target | Minimum Acceptable |
|-----|--------|--------------------|
| PPM Completion Rate | 98% | 95% |
| Emergency Response | 100% within 1 hour | 95% |
| Urgent Response | 98% within 4 hours | 95% |
| Helpdesk Calls Answered | 95% within 30 seconds | 90% |
| Work Order Completion (Routine) | 90% on time | 85% |
| Client Satisfaction Score | 4.0/5.0 | 3.5/5.0 |
| Statutory Compliance | 100% | 100% |

SCHEDULE 5 — FEES

Management Fee: £14,250 per month (excl. VAT)
Annual Works Budget: £85,000 per year
Emergency Call-Out Rate (outside hours): £175 per hour
Specialist Contractor Coordination Fee: 10% of specialist contractor invoices

IN WITNESS WHEREOF:

{company} Ltd.:
Name: _________________________
Title: Head of Operations
Date: 1 March 2024

Ironbridge Facilities Group Ltd.:
Name: _________________________
Title: Operations Director
Date: 1 March 2024
"""


# ══════════════════════════════════════════════════════════════════════════
# Main
# ══════════════════════════════════════════════════════════════════════════

def main() -> None:
    print("=" * 60)
    print("Generating real-format contract documents...")
    print("=" * 60)

    p = load_profile()

    print("\n  Contracts (long-form, no frontmatter):")
    write_doc("contract_it_services.txt", generate_it_services_agreement(p))
    write_doc("contract_professional_services.txt", generate_professional_services_agreement(p))
    write_doc("contract_facilities_management.txt", generate_facilities_management_agreement(p))

    print(f"\n{'=' * 60}")
    print(f"✅ 3 long-form contracts written to data/documents/real/")
    print(f"{'=' * 60}")
    print("\n  These simulate real externally-sourced contracts:")
    print("    - No YAML frontmatter (metadata inferred from overrides in ingest_documents.py)")
    print("    - Longer than synthetic templates (4,000-8,000 chars)")
    print("    - Dense clause numbering (tests contract chunking strategy)")
    print("\n  Run next: uv run python scripts/ingest_documents.py")


if __name__ == "__main__":
    main()
