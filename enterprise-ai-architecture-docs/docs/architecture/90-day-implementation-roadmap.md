# 90-Day Implementation Roadmap

## Guiding rule

Every week must produce a runnable, testable increment. The objective is a credible vertical-slice MVP, not a feature-complete enterprise platform.

| Week | Focus | Deliverable | Acceptance evidence |
|---|---|---|---|
| 1 | Python engineering foundation | Metadata processor | Typed functions, unit tests, lint/type checks |
| 2 | Pydantic and domain schemas | Validated document models | Valid/invalid payload tests and schema output |
| 3 | Async Python, FastAPI, pytest | Document API | API tests, error contract, Docker-ready service |
| 4 | LLM integration and structured output | Invoice extraction prototype | Schema-valid outputs and provider error handling |
| 5 | Evaluation and validation | Ground-truth evaluation harness | Repeatable metrics and documented failure cases |
| 6 | Workflow, review, retries, idempotency | Reliable processing workflow | Duplicate submission and retry tests |
| 7 | Provider abstraction and model configuration | Provider adapter boundary | Fake-provider tests and at least one working provider |
| 8 | ASP.NET Core integration | Enterprise API to AI service flow | Integration and contract tests |
| 9 | Generic connector, webhooks, retrieval | End-to-end external integration | Test system submits a document and receives result |
| 10 | Tenant-aware security | Tenant isolation baseline | Cross-tenant negative tests |
| 11 | Observability and cost visibility | Correlated telemetry | Trace across API, job, AI call; basic cost metrics |
| 12 | Docker and Azure deployment | Azure proof of concept | Repeatable deployment and smoke tests |
| 13 | On-prem packaging and end-to-end hardening | Reference deployment and demo | Fresh-environment installation, backup/restore check, demo script |

## Weekly evaluation rubric (100 points)

- Technical understanding: 15
- Independent implementation: 20
- Testing and evaluation: 20
- Architecture and boundaries: 15
- Production readiness and security: 15
- Documentation: 5
- Business value and demonstration: 10

## Scope guardrails

Do not build a plugin marketplace, generalized SDK, multiple ERP plugins, Kubernetes platform, or full billing engine during this roadmap. Select one native plugin target only if customer discovery validates it and the API-first vertical slice is stable.

## Final demonstration

Demonstrate:
1. A user submits an invoice from a test enterprise application.
2. The platform creates an asynchronous job.
3. The AI service extracts structured data.
4. Validation identifies issues and confidence gaps.
5. A reviewer approves or corrects the result.
6. The platform emits a signed webhook.
7. The connector maps approved values into the test system.
8. The same services run in an Azure proof of concept and a documented Docker Compose on-prem reference.
