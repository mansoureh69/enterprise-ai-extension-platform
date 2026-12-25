# Technology Constitution v2.0

- Status: Proposed baseline
- Scope: Enterprise AI Extension Platform
- Review cadence: At each major release or material architecture change

## 1. Product principles

1. **API-first, not API-only.** Every core capability must have a documented, versioned API. Native extensions and user interfaces consume those contracts.
2. **Integrate, do not replace.** The platform augments existing ERP, CRM, accounting, and custom enterprise applications.
3. **Build once, integrate through adapters.** AI business capabilities live in the platform core; connectors translate external systems into platform contracts.
4. **Cloud-ready, not cloud-dependent.** Azure is the primary managed-cloud target. The core application must remain containerized and avoid unnecessary hard dependencies on Azure-specific services.
5. **On-premises is a deployment profile.** It is not a separate product fork. Differences belong in infrastructure adapters and configuration.
6. **Human accountability.** AI output is a proposal or extracted result, not an authorized business decision unless a customer explicitly configures an approved automation policy.
7. **Security and tenant isolation are architectural requirements**, not later enhancements.
8. **Prefer a modular monolith** for enterprise business capabilities until independently scaling or deploying a module is justified by evidence.

## 2. Approved technology baseline

| Concern | Standard |
|---|---|
| Cloud | Microsoft Azure |
| AI engineering | Python 3.12+ |
| AI HTTP service | FastAPI |
| Runtime validation | Pydantic |
| Enterprise backend | ASP.NET Core / C# |
| Enterprise backend architecture | Modular Monolith |
| Frontend | Next.js / React / TypeScript |
| Operational database | PostgreSQL |
| Vector search | pgvector |
| Containers | Docker |
| CI/CD | GitHub Actions |
| API contracts | OpenAPI |
| Integration | REST APIs and Webhooks |
| Async messaging | Azure Service Bus in Azure; RabbitMQ is an on-premises candidate |
| Identity federation | OAuth 2.0 / OpenID Connect |
| Authorization | RBAC, with tenant-scoped authorization |
| Observability | OpenTelemetry |
| Cloud object storage | Azure Blob Storage |
| On-prem object storage | S3-compatible storage adapter, where required |

Technology versions must be pinned and reviewed during implementation. Do not interpret this table as a requirement to deploy every listed infrastructure component in the first iteration.

## 3. Service boundaries and ownership

### ASP.NET Core Enterprise Backend owns

- Tenant and organization lifecycle.
- Platform users, roles, permissions, and integration credentials.
- Business workflow state and approval decisions.
- Job lifecycle and orchestration state.
- Connector registration and configuration.
- Audit records and usage accounting.
- Public enterprise-facing API.

### Python AI Service owns

- Document parsing and extraction.
- OCR and model-provider interaction.
- Prompt and model execution logic.
- AI-specific transformations and structured output generation.
- AI evaluation utilities and execution telemetry.

The AI service must not directly mutate enterprise workflow state or make customer-specific accounting/ERP posting decisions.

## 4. Dependency rules

- Domain and application logic must not depend directly on web frameworks, cloud SDKs, or specific AI providers.
- External systems are accessed through adapters.
- Provider-specific SDKs stay behind AI provider interfaces.
- Connector-specific mappings stay inside the relevant connector.
- Modules communicate through explicit application interfaces or versioned events; avoid direct cross-module table access.
- The Python service communicates with the enterprise backend through documented contracts.
- Shared contracts must be versioned and tested for compatibility.

## 5. API and event standards

- Use `/api/v1` for the first stable public API version.
- Publish OpenAPI specifications.
- Use explicit request and response schemas.
- Use stable error codes and correlation identifiers.
- Long-running work uses job-based asynchronous processing.
- Mutating requests that may be retried must support idempotency.
- Webhook delivery must support signatures, retries, event identifiers, and replay protection.
- Breaking contract changes require a new version or a documented migration strategy.

## 6. Data principles

- PostgreSQL is the default operational database.
- pgvector is the initial vector-search option; do not introduce a separate vector database without a demonstrated requirement.
- Original documents and derived artifacts belong in object storage, not large database blobs by default.
- Every tenant-owned record must have an explicit tenant ownership model.
- Data access must be tenant-scoped in the application layer; database-level controls may provide defense in depth.
- Define retention, deletion, backup, and export behavior for customer data.
- Do not use customer data for model training by default.

## 7. Deployment principles

- All deployable services must have Dockerfiles and health/readiness endpoints.
- Local development must be reproducible with documented setup instructions.
- Azure deployment should prefer managed services when they reduce operational burden.
- On-premises packaging must document prerequisites, ports, secrets, storage, backup, upgrades, and support boundaries.
- Keep environment-specific configuration outside source code.
- Kubernetes is not a default requirement for the first 90 days.

## 8. Security principles

- Authenticate every external integration.
- Authorize every tenant-scoped operation.
- Apply least privilege to service identities and connector credentials.
- Encrypt traffic in transit and sensitive data at rest.
- Store secrets in Key Vault in Azure and an appropriate customer-controlled secret store on-premises.
- Treat documents, retrieved content, and model outputs as untrusted input.
- Protect against prompt injection, data exfiltration, SSRF, unsafe file handling, and cross-tenant access.
- Record security-relevant actions in an audit trail.
- Never expose internal prompts, secrets, or other tenants' data in API responses or logs.

## 9. Quality gates

A feature is not complete until it has:
- Automated tests at the appropriate unit, integration, and contract levels.
- Input validation and explicit error behavior.
- Structured logs and correlation identifiers.
- Authorization and tenant-isolation tests where applicable.
- Documentation for public contracts and operational configuration.
- A measurable acceptance criterion.

AI features additionally require an evaluation dataset, documented metrics, and a defined review threshold.

## 10. Explicit non-goals for the first 90 days

- Public plugin marketplace.
- General-purpose third-party SDK.
- Many native ERP plugins.
- Kubernetes-based deployment platform.
- Full billing/subscription engine.
- Universal support for arbitrary customer databases.
- Fully autonomous financial posting without human approval and customer-specific controls.

## 11. Change control

A deviation from this constitution must be documented in an ADR or an amendment to this document. The change must explain the business need, alternatives, operational consequences, and migration impact.
