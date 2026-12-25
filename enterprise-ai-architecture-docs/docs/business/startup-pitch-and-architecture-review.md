# Architecture Review and Startup Pitch: Approva

- Status: Draft for discussion
- Date: 2026-12-19
- Inputs: `technology-constitution.md`, `architecture/*.md`, `security/security-architecture.md`, ADR-001 to ADR-015, current `src/` code
- Working name: **Approva** (placeholder, check trademark before use)

Market figures in this document are directional estimates. Verify each against a current source before putting it in front of investors.

---

## Part 1: Review

### 1.1 Verdict

The architecture pack is a strong engineering baseline. It is honest about status, keeps scope small, and makes the right calls on boring technology (modular monolith, PostgreSQL + pgvector, Docker Compose, no Kubernetes). Human approval, tenant isolation and provider abstraction are in from day one, which is rare and valuable.

It is not yet a startup plan, for three reasons:

1. **It describes a document extraction platform, not an AI agent platform.** There is no agent runtime, tool model, action policy or agent memory. The pitch you want ("AI agents that make organizations more efficient") is not supported by the current design.
2. **It has no customer, problem or money in it.** No persona, no measured pain, no pricing, no value metric, no discovery plan.
3. **The 90-day roadmap is a personal learning plan mixed with a product plan.** The weekly rubric ("technical understanding: 15 points") belongs in a learning journal, not in a document an investor or design partner reads.

### 1.2 Senior AI engineer review

| # | Finding | Severity | Recommendation |
|---|---|---|---|
| A1 | No agent layer. LLM use is limited to one-shot structured extraction. | High | Add an Agent Orchestration module and an **Action Gateway** (section 4.3). Write ADR-016. |
| A2 | Evaluation is required (constitution §9) but never specified. | High | Define metrics now: field-level precision/recall/F1, touchless (straight-through) rate, human correction rate, cost per document, p95 latency. Gate merges on a golden dataset in CI. |
| A3 | "Field-level confidence" will come from the LLM, which is poorly calibrated. | High | Derive confidence from deterministic checks: line items sum to total, tax math, vendor master match, PO / goods receipt match (3-way match), duplicate detection. Use LLM confidence only as one weak signal. |
| A4 | No LLM operations: prompt versioning, model routing, caching, per-tenant budgets. | Medium | Version prompts with the extraction profile; route to a small model first and escalate on failed validation; cache by document hash; enforce per-tenant token quotas. Cost per document decides gross margin. |
| A5 | All 15 ADRs share the same three boilerplate "Alternatives considered". | Medium | Rewrite with real alternatives. Example, ADR-003: Python-only stack; .NET-only with Semantic Kernel; split stack (chosen). A CTO doing due diligence will notice this first. |
| A6 | Two-language stack (C# + Python) for a team of 1 to 4. | Medium | Defensible if the founder is strongest in C# and the first channel is Microsoft. State that reason in ADR-003, and accept 2x CI, 2x hiring profile and a contract test suite as the cost. |
| A7 | Message broker (Service Bus / RabbitMQ) in the MVP. | Low | For MVP load, a PostgreSQL job table with `FOR UPDATE SKIP LOCKED` plus the outbox in the same database removes one piece of infrastructure in both deployment profiles. Add a broker when measured throughput needs it. |
| A8 | Prompt-injection controls are listed, but agents with tools raise the risk sharply. | High (once agents ship) | Agents never hold credentials. Every tool call is a typed command checked by the Action Gateway (tenant, role, policy, budget) before a connector runs it. |
| A9 | Data handling for providers not stated. | Medium | Require zero-data-retention terms with model providers, regional endpoints for EU customers, PII redaction before prompts where possible, and a documented position on GDPR and the EU AI Act. |

### 1.3 Forward deployed engineer review

The FDE question is: how many days from signed contract to the first real invoice processed in the customer's ERP?

| # | Gap | Recommendation |
|---|---|---|
| F1 | No onboarding playbook. | Define a 2-week pilot: day 1 sandbox access, day 3 first documents through, day 10 first approved write-back. Track "time to first value" as a company KPI. |
| F2 | Customer rules would end up in code. | Make validation rules, GL coding hints, approval routing and field mappings **tenant configuration**, editable in the platform UI, versioned and audited. |
| F3 | Review UI is not specified, yet it is where users spend their day. | Spec the reviewer screen: document left, fields right, evidence highlight on the page, keyboard-first, one-click approve, bulk approve for high-confidence items. |
| F4 | On-prem from the first 90 days. | Keep Docker Compose as the reference, but ship on-prem only for a paying design partner who needs it. On-prem support is the most expensive thing a small team can promise. |
| F5 | No connector certification process. | Per connector: sandbox, recorded fixture tests, mapping document, health check, upgrade policy (already listed in integration-architecture §8, so turn it into a checklist). |
| F6 | Customer discovery is "later". | Start discovery in week 1, in parallel with engineering: 20 interviews, 3 design partners signed by day 60. |

### 1.4 Business analyst review

- **Missing problem statement.** "Reusable AI capabilities for enterprise applications" is a technology, not a pain. Lead with: "Finance teams at mid-market companies spend most of their AP time on exceptions, not on data entry."
- **Missing personas.** Buyer: CFO / Finance Director. Champion: AP Manager / Controller. User: AP clerk. Gatekeeper: IT / ERP admin. Channel: ERP implementation partner.
- **Missing value metric.** Charge per processed document (aligned to customer value), with a platform fee floor.
- **Missing KPIs for the customer.** Cost per invoice, touchless rate, invoice cycle time, exception resolution time, early-payment discounts captured, duplicate payments prevented.
- **Missing competitive analysis.** See section 3.3.

### 1.5 Code review (current `src/`)

Matches week 1 of the roadmap. Small issues:

- `src/document_intelligence_ai/docs/mansoureh-esmaeili-resume.pdf` sits inside the package and will be shipped in the built wheel. Move it out of `src/` (or out of the repo) before any build or publish.
- `pyproject.toml` description is still "Add your description here"; root `README.md` is empty.
- The console script points at `__init__.main`, which prints "Hello", while the real entry points live in `main.py` and `file_metadata.py`.
- No tests yet, although `pytest` is a dev dependency and the roadmap calls for them in week 1.

---

## Part 2: The Pitch

### 2.1 One-liner

**Approva gives mid-market finance teams AI agents that process and resolve back-office documents inside the ERP they already use, with a human approval gate on every consequential action.**

### 2.2 Elevator pitch (60 seconds)

> Every mid-market company runs accounts payable the same way: invoices arrive by email in every format, a clerk types them into the ERP, chases missing PO numbers, codes them to the ledger and routes them for approval. Capture tools solved the typing. They did not solve the exceptions, which is where the hours go.
>
> Approva deploys AI agents that do the whole job: read the invoice, match it to the PO and goods receipt, code it, draft the email to the vendor about the missing information, and queue it for approval. A person approves every posting. Every action is logged.
>
> We plug into the ERP the customer already runs, starting with Microsoft Dynamics 365 Business Central, and we run in our cloud or theirs. Customers pay per document processed. Our target is 60% of invoices touchless and the cost per invoice cut by more than half within 90 days of go-live.

### 2.3 Problem

- AP teams in companies with 100 to 2,000 employees still handle most invoices manually or semi-manually.
- Industry benchmarks commonly put fully manual invoice processing at roughly $10 to $15 per invoice and best-in-class automated processing at roughly $2 to $3 (verify current figures, e.g. APQC, Ardent Partners).
- OCR / capture tools extract fields, but humans still handle the **exceptions**: no PO match, price variance, missing data, duplicates, wrong vendor, GL coding. That is the expensive part.
- Large AP suites (Coupa, Basware, Tipalti) are heavy for mid-market budgets and often want to replace processes rather than fit into the existing ERP.
- Regulated or security-conscious customers cannot send documents to a SaaS they cannot control.

### 2.4 Solution

AI agents that **propose**; a platform that **disposes**.

| Agent | What it does | Autonomy in MVP |
|---|---|---|
| Intake agent | Watches an inbox / upload / API, classifies documents, detects duplicates | Automatic |
| Extraction agent | Structured extraction with page-level evidence | Automatic |
| Matching agent | 2-way / 3-way match against PO and goods receipt from the ERP | Automatic, findings only |
| Coding agent | Suggests GL account, cost center, tax code from history | Proposal, human approves |
| Exception agent | Explains each exception and drafts the vendor or buyer email | Draft only, human sends |
| Posting agent | Writes the approved invoice to the ERP through the connector | Only after human approval |

Customers can raise autonomy per agent and per rule (for example "auto-approve matched invoices under $500 from known vendors") through an explicit, audited policy, never by default.

### 2.5 Why now

- LLMs became reliable enough at structured extraction and reasoning over messy documents in 2024 to 2026, and cost per call keeps falling.
- E-invoicing mandates in Europe (for example in Germany, France, Belgium and Poland, with dates between 2025 and 2028) force mid-market companies to revisit their AP process now.
- ERP vendors are adding native AI, which educates the market but leaves cross-ERP, on-prem and exception handling open.

### 2.6 Why us

- Senior .NET / enterprise engineering plus AI engineering in one founder: the platform is designed for enterprise integration from the first line (tenant isolation, audit, approvals, contracts).
- Architecture already designed for the two things mid-market and regulated buyers ask about first: "Does it work with our ERP?" and "Can it run in our environment?"

*(Add founder background, prior customers and domain experience here.)*

---

## Part 3: Customer and Market

### 3.1 Ideal customer profile (first 12 months)

- Company size: 100 to 2,000 employees, 1,000 to 20,000 supplier invoices per month.
- ERP: Microsoft Dynamics 365 Business Central first (Azure + C# fit, AppSource distribution, large partner network). Next candidates after discovery: NetSuite, Sage Intacct, Odoo, Acumatica.
- Region: start with one region where the founder can sell in person; EU e-invoicing mandates make the DACH / Benelux / France area attractive.
- Signals: AP team of 3+ people, growth or acquisition, ERP recently migrated, audit findings on AP, e-invoicing deadline.

### 3.2 Market size (directional, verify)

| Layer | Definition | Rough order of magnitude |
|---|---|---|
| TAM | Global AP automation + intelligent document processing software | Several $B per year, growing 10 to 30% per year depending on source |
| SAM | Mid-market companies on supported ERPs in target regions | Low hundreds of $M per year |
| SOM (5 years) | 500 customers × ~$40k ARR | ~$20M ARR |

Build the bottom-up number from real data: count of Business Central customers in the target region × share with 1,000+ invoices / month × expected price.

### 3.3 Competition

| Category | Examples | Their strength | Our angle |
|---|---|---|---|
| ERP-native AI | Microsoft Copilot in Business Central, ERP vendors' own capture | Already installed, cheap | Cross-ERP, exception handling agents, on-prem, deeper audit |
| Document capture add-ons | Continia, ExFlow, other BC partners' tools | Mature in BC channel | Agentic resolution beyond capture; modern AI extraction |
| IDP platforms | Rossum, Hypatos, Nanonets, ABBYY, Docsumo | Extraction quality, scale | We own the workflow to posting, not just the extraction |
| AP suites | Stampli, Bill, Tipalti, Medius, Basware, Coupa | Full procure-to-pay, payments | Lighter, fits existing ERP, priced for mid-market |

**Main risk:** Microsoft ships good-enough AI inside Business Central. Mitigation: be the best at exceptions and policy-governed automation, support more than one ERP within 18 months, and win the partner channel (partners earn implementation revenue on us; they earn little on a native feature).

---

## Part 4: Architecture (target)

### 4.1 What stays from the current pack

Keep: API-first (ADR-001), modular monolith (ADR-002), separate Python AI service (ADR-003), connectors (ADR-004), cloud + customer-managed profiles (ADR-005), logical tenant isolation (ADR-006), PostgreSQL + pgvector (ADR-007), async jobs (ADR-008), provider abstraction (ADR-009), human-in-the-loop (ADR-010), OpenAPI (ADR-011), OIDC + RBAC (ADR-012), OpenTelemetry (ADR-013), Docker (ADR-014), plugins after API stability (ADR-015).

### 4.2 What changes

1. **Add the agent layer** (section 4.3, new ADR-016).
2. **Add an Evaluation module** with golden datasets per document type and per tenant, run in CI and nightly (new ADR-017).
3. **Add a Policy module** in the enterprise backend: autonomy rules per tenant, agent and action (part of ADR-016).
4. **Use PostgreSQL as the job queue for MVP**; keep the broker abstraction for later (amend ADR-008).
5. **Model router** in the AI service: small model first, escalate on validation failure, cache by content hash (amend ADR-009).

### 4.3 Agent layer: "agents propose, platform disposes"

```mermaid
flowchart LR
    subgraph Edge
        ERP[Customer ERP / email / API]
        UI[Review UI - Next.js]
    end

    subgraph Backend[ASP.NET Core modular monolith]
        API[Public API /api/v1]
        JOBS[Jobs & workflow]
        GW[Action Gateway]
        POL[Policy engine]
        REV[Human review]
        AUD[Audit]
        CON[Connectors]
    end

    subgraph AI[Python AI service]
        ORCH[Agent orchestrator]
        TOOLS[Tool schemas - read-only + propose]
        EXT[Extraction / OCR]
        ROUTER[Model router]
        EVAL[Evaluation harness]
    end

    DB[(PostgreSQL + pgvector + job queue)]
    OBJ[(Object storage)]
    LLM[LLM providers]

    ERP --> API --> JOBS --> ORCH
    ORCH --> EXT --> ROUTER --> LLM
    ORCH -- typed action request --> GW
    GW --> POL
    POL -- needs approval --> REV --> UI
    POL -- allowed --> CON --> ERP
    GW --> AUD
    JOBS --> DB
    EXT --> OBJ
```

Rules:

- The agent orchestrator runs in the Python service and can only **read** (through scoped, short-lived references) and **request actions**. It holds no ERP credentials and no database credentials.
- Every action request is a typed, versioned command (for example `ProposeGlCoding`, `DraftVendorEmail`, `PostPurchaseInvoice`) sent to the Action Gateway in the backend.
- The gateway checks tenant, caller identity, action schema, policy and budget, then either executes through a connector, queues for human approval, or rejects. Every decision is written to the audit log.
- Agents have per-job limits: maximum steps, maximum tokens, maximum cost, wall-clock timeout. Hitting a limit moves the job to `needs_review`, never to silent failure.
- Agent memory is per tenant: vendor history, past corrections and coding decisions stored in PostgreSQL / pgvector, used as retrieval context. Human corrections are the main learning signal; customer data is not used to train shared models by default.

### 4.4 Quality and cost targets for the MVP

| Metric | Target at pilot end |
|---|---|
| Header-field F1 (vendor, number, date, totals, tax) | ≥ 0.97 |
| Line-item F1 | ≥ 0.90 |
| Touchless rate (no human field correction) | ≥ 50%, path to 70% |
| Model cost per document | ≤ $0.05 |
| p95 processing time | ≤ 60 s |
| Cross-tenant access defects | 0 (automated negative tests) |

---

## Part 5: Business Plan

### 5.1 Business model and pricing (hypothesis to test)

| Plan | For | Price | Includes |
|---|---|---|---|
| Starter | 1 entity, < 2,000 docs / month | $1,000 / month | Cloud, 1 ERP connector, standard agents |
| Growth | Multi-entity, < 10,000 docs / month | $3,500 / month | Policy automation, custom validation rules, SSO |
| Enterprise | Large or regulated | From $60k / year | Customer-managed deployment, SLA, dedicated FDE |
| Overage | All plans | $0.20 to $0.40 / doc | Above plan volume |
| Implementation | Optional, FDE-led | $5k to $25k one-time | Connector setup, mapping, rule configuration |

### 5.2 Customer ROI example

Company with 5,000 invoices per month, current fully loaded cost $10 per invoice = **$50,000 / month**.

With Approva (Growth plan, 60% touchless):

- Platform: $3,500 / 5,000 = $0.70 per invoice
- 60% touchless invoices, spot-check at ~$0.50 each = $0.30 per average invoice
- 40% exceptions, faster handling at ~$6 each = $2.40 per average invoice
- Total ≈ **$3.40 per invoice ≈ $17,000 / month**

Saving ≈ **$33,000 / month**, payback inside the first month after go-live. Use the customer's own numbers in every proposal.

### 5.3 Unit economics targets

- Software gross margin ≥ 75% (model cost, hosting, support); implementation services run near break-even.
- Average contract value year 1: ~$30k to $45k ARR.
- CAC payback < 12 months; net revenue retention > 110% through volume growth and new agents.

### 5.4 Go-to-market

1. **Months 0 to 6, founder-led.** 20 discovery interviews with AP managers and Business Central partners. Sign 3 design partners (free or discounted pilot, in exchange for data access, weekly feedback and a reference).
2. **Months 6 to 12, partner channel.** Recruit 3 to 5 Business Central implementation partners; give them implementation margin and a certified onboarding playbook. List on Microsoft AppSource once the native extension exists (ADR-015).
3. **Months 12 to 24, expand.** Second ERP based on pipeline data; second process (AR collections or purchase-order intake) using the same agent platform.

### 5.5 Roadmap and milestones

| Period | Product | Business | Exit criteria |
|---|---|---|---|
| Days 0 to 90 | Vertical slice from the current pack + agent layer v0 (intake, extraction, matching, review, posting with approval) | 20 interviews, 3 design partners | One partner processing real invoices end-to-end |
| Months 4 to 6 | Coding + exception agents, policy rules, BC native extension | 2 to 3 paid pilots, SOC 2 Type I started | Touchless ≥ 50%, first paid invoice |
| Months 7 to 12 | Multi-entity, customer-managed deployment, eval dashboard | 10 customers, ~$300k ARR, 3 partners | Seed-ready metrics |
| Months 13 to 24 | Second ERP, second process | ~$1.5M ARR, SOC 2 Type II | Series A |

### 5.6 Team and funding ask

Pre-seed: **$750k to $1M for 18 months**.

| Use | Share |
|---|---|
| Team: founder/CTO, 1 forward deployed engineer, 1 full-stack engineer, part-time GTM lead from month 6 | ~70% |
| Cloud, model costs, tooling | ~10% |
| Security and compliance (pen test, SOC 2) | ~10% |
| Sales and partner marketing | ~10% |

### 5.7 Key risks

| Risk | Mitigation |
|---|---|
| ERP vendor ships native AI good enough for most | Win on exceptions, policy automation, multi-ERP, on-prem; partner channel |
| Extraction errors cause wrong payments | Human approval on posting by default; deterministic validation; audit trail; per-tenant eval |
| Model cost or provider changes | Provider abstraction, model router, cost budgets per tenant |
| Long enterprise sales cycles | Target mid-market, ERP partner channel, 2-week pilot with clear ROI |
| Small team spread across two languages and two deployment profiles | Cloud-first; on-prem only for paying customers; strict non-goals from the constitution |
| Data protection / AI regulation | Zero-retention provider terms, regional hosting, documented AI Act and GDPR position, no training on customer data |

---

## Part 6: Next actions on the architecture pack

1. Write **ADR-016 Agent orchestration and Action Gateway** (section 4.3).
2. Write **ADR-017 Evaluation and quality gates** with the metrics in section 4.4.
3. Amend ADR-008 (PostgreSQL queue for MVP) and ADR-009 (model routing, caching, budgets).
4. Rewrite "Alternatives considered" in all ADRs with real options.
5. Add a short **PRD**: personas, problem, KPIs, MVP user stories, reviewer screen spec.
6. Split the 90-day roadmap into a product roadmap (for partners and investors) and a personal learning plan.
7. Move the resume PDF out of `src/`, fill in the `pyproject.toml` description and root `README.md`.
