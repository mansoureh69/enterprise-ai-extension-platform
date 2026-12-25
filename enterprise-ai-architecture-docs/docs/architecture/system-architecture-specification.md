# System Architecture Specification

- Version: 1.0
- Status: Proposed baseline
- Product: Enterprise AI Extension Platform

## 1. Purpose

Provide reusable AI capabilities to existing enterprise applications through APIs, webhooks, connectors, and native extensions. Support both Azure-hosted and customer-managed deployments without maintaining separate product codebases.

## 2. System context

The platform integrates with:
- Commercial ERP, CRM, and accounting products.
- Customer-built internal applications.
- Legacy applications that can expose APIs, files, databases, or scheduled exports.
- Human users who review AI results through the host application or platform UI.

The platform does not replace the customer's system of record. The customer's ERP/CRM remains authoritative for its business records unless a specific integration agreement says otherwise.

## 3. Logical architecture

### 3.1 Experience and integration edge

- Public Enterprise API: authenticated entry point for platform capabilities.
- Webhooks: asynchronous event delivery to customer systems.
- Generic REST connector: configurable adapter for customer APIs.
- Native plugins: platform-specific UI and workflow adapters.
- Platform web app: administration, configuration, review, and operational visibility.

### 3.2 Enterprise application layer

Implemented initially as an ASP.NET Core Modular Monolith.

Logical modules:
- Tenants and Organizations.
- Identity and Access Control.
- Integrations and Connector Registry.
- Document Jobs and Workflow.
- Human Review and Approval.
- Audit.
- Usage and Cost Accounting (basic telemetry first; commercial billing later).

This is a logical module list, not a requirement to create a separate deployment or database per module.

### 3.3 AI execution layer

Implemented as an independent Python/FastAPI service.

Capabilities:
- File and document parsing.
- OCR adapter.
- LLM provider abstraction.
- Structured extraction.
- Confidence and provenance metadata.
- AI-specific validation and normalization.
- Embeddings and retrieval capabilities when required.

The AI service returns technical extraction results. Business approval, posting, and customer-specific policy remain in the enterprise backend or target application.

### 3.4 Infrastructure layer

- PostgreSQL for operational data.
- pgvector for vector retrieval when needed.
- Object storage for originals and derived files.
- Message broker for asynchronous execution.
- OpenTelemetry for traces, metrics, and correlated logs.
- Docker for packaging.

## 4. Deployment topology

### Azure profile

- Next.js web application.
- ASP.NET Core API.
- Python AI service.
- Managed PostgreSQL.
- Azure Blob Storage.
- Azure Service Bus.
- Key Vault.
- OpenTelemetry-compatible monitoring.

Azure Container Apps is a candidate for early container hosting. Final hosting selection depends on workload, networking, customer requirements, and cost.

### Customer-managed profile

- Docker Compose for the initial supported reference deployment.
- ASP.NET Core API and Python AI service as separate containers.
- PostgreSQL with pgvector.
- RabbitMQ where asynchronous messaging is required.
- S3-compatible object storage where required.
- Customer-controlled secrets and certificates.
- OpenTelemetry Collector and customer-selected observability backend.

The first on-premises release should have a clearly documented support matrix. Do not promise compatibility with every Linux distribution, database version, GPU, or identity provider.

## 5. Primary processing flow: document extraction

1. A user or external system submits a document through a connector or public API.
2. The Enterprise API authenticates the caller and resolves tenant and integration context.
3. The API validates file constraints, stores the document, creates a job, and records an idempotency key.
4. The job is queued.
5. A worker invokes the AI service with a scoped document reference and extraction profile.
6. The AI service parses the document, invokes OCR/LLM providers, and returns a versioned structured result.
7. The enterprise application validates the result against business rules.
8. The workflow is marked as requiring review or eligible for a configured next step.
9. A webhook is delivered, or the client polls the job endpoint.
10. A human reviewer may correct, approve, or reject the extracted values.
11. The platform records the decision and audit event.
12. The connector maps approved data back to the target system when explicitly configured.

## 6. Ownership boundaries

| Data / responsibility | Owner |
|---|---|
| Tenant, user, role, integration config | Enterprise Backend |
| Job lifecycle and workflow status | Enterprise Backend |
| Approval and business decision | Enterprise Backend / customer system |
| AI execution and extraction result generation | AI Service |
| Original document and derived files | Object storage, governed by Enterprise Backend metadata |
| Connector-specific field mapping | Connector |
| Target ERP business record | Customer's system of record |
| Audit event | Enterprise Backend |

Avoid direct cross-service database writes. The AI service should receive scoped references or short-lived access rather than broad database credentials.

## 7. Multi-tenancy

Initial model:
- Every tenant-owned entity includes tenant identity.
- Tenant context is derived from authenticated identity or a validated integration credential, never trusted from an arbitrary request body.
- Authorization checks enforce tenant scope for reads and writes.
- Background jobs carry immutable tenant and correlation context.
- Object-storage paths and access policies are tenant-scoped.
- Logs and traces must not leak document contents or secrets.

Start with shared application infrastructure and logical tenant isolation. Consider schema-per-tenant or database-per-tenant only when customer isolation, regulation, or operational requirements justify the additional complexity.

## 8. Contracts

Public API:
- Versioned under `/api/v1`.
- Described by OpenAPI.
- Uses stable error envelopes.
- Supports correlation IDs.
- Uses idempotency for retryable mutations.

Async job states:
- `accepted`
- `queued`
- `processing`
- `needs_review`
- `completed`
- `failed`
- `cancelled`

The exact transition rules must be enforced by the enterprise backend.

Extraction result should include:
- Schema version.
- Document type.
- Extracted fields.
- Field-level confidence where available.
- Source evidence or page/region provenance where available.
- Validation findings.
- Model/provider metadata appropriate for audit without exposing secrets.

## 9. Reliability

- Use bounded retries with exponential backoff and jitter.
- Separate transient failures from permanent validation failures.
- Use idempotency keys for request submission.
- Use an outbox pattern when publishing events from committed database transactions.
- Design webhook delivery as at-least-once; consumers must deduplicate by event ID.
- Add dead-letter handling and operational replay procedures when a message broker is introduced.
- Define timeouts and cancellation behavior for AI provider calls.

## 10. Observability

Every request and job should carry:
- `correlation_id`
- `tenant_id` (safe internal identifier; avoid exposing sensitive identifiers)
- `job_id`
- `integration_id` where applicable

Capture:
- Request and job latency.
- Success/failure counts.
- Queue depth and processing age.
- Provider latency and error rates.
- Token usage and estimated cost.
- Human correction and approval rates.
- Extraction quality metrics from evaluation datasets.

Do not log raw documents, access tokens, secrets, or unrestricted prompts by default.

## 11. Security and trust boundaries

Treat customer systems, uploaded documents, retrieved text, connector responses, and model outputs as untrusted. Enforce file type/size limits, malware scanning where required, SSRF protection, output validation, tenant-scoped authorization, and signed webhooks.

AI output must not trigger irreversible business actions without explicit customer policy and authorization.

## 12. Initial MVP scope

Included:
- Invoice/document extraction vertical slice.
- One generic REST integration.
- Async job processing.
- Human review state.
- OpenAPI contract.
- Docker Compose reference deployment.
- Azure deployment proof of concept.
- Basic tenant-aware authorization and audit.

Deferred:
- Marketplace.
- Multiple production ERP plugins.
- Universal connector SDK.
- Full commercial billing.
- Kubernetes.
- Fully automated posting of financial records.

## 13. Architecture quality attributes

Priorities:
1. Security and tenant isolation.
2. Integration reliability.
3. Extraction quality and explainability.
4. Deployment repeatability.
5. Maintainability and modularity.
6. Cost visibility.
7. Horizontal scalability when supported by measured workload evidence.
