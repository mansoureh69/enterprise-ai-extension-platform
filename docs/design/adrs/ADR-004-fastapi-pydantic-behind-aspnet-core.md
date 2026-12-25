---
id: "ADR-004"
title: "FastAPI and Pydantic v2 service behind an ASP.NET Core backend"
type: "adr"
status: "accepted"
version: "1.0"
created: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-006", "NFR-008", "NFR-009"]
satisfies_fr: ["FR-005", "FR-006"]
evidence: "documented"
---

# ADR-004: FastAPI and Pydantic v2 service behind an ASP.NET Core backend

## Status
Accepted (retroactive record: `fastapi` and `pydantic` are declared runtime dependencies in `pyproject.toml`; the split follows ENT-ADR-002/003).

## Context
The enterprise pack makes this repo the independent Python AI execution service (ENT-ADR-003) behind an ASP.NET Core modular monolith that owns tenants, jobs, workflow, approvals and audit (ENT-ADR-002), with OpenAPI under `/api/v1` (ENT-ADR-011). Stated reason: the founder is strongest in C#, while the Python ecosystem is where the AI libraries are. Neither dependency is imported yet.

## Decision
We will build this service on FastAPI with Pydantic v2 models, as an independent deployable. It is stateless and must NOT mutate workflow state; the backend owns that.

## Alternatives considered
- Python-only (this service also owns jobs, tenants, UI API): one language and one pipeline, but contradicts the C#-strength rationale and duplicates enterprise workflow, audit and RBAC work the .NET side is meant to hold.
- .NET-only with Semantic Kernel: one language, one deployable, strong typing. Rejected because the Python AI ecosystem (Pydantic AI, eval and parsing libraries; ENT-ADR-003) moves faster and the roadmap relies on it; accepted that this is a judgement, not measured.
- Flask/Litestar instead of FastAPI: viable, but loses first-class Pydantic and OpenAPI generation that ADR-007 depends on.

## Consequences
- Easier: automatic OpenAPI, Pydantic validation, async-ready, matches the enterprise baseline.
- Accepted cost (two-language cost): two CI pipelines, two toolchains and a hiring profile covering both Python and .NET, plus a contract test suite across the boundary (DI-006) so the two sides cannot drift silently. Cross-service debugging needs the correlation id (ADR-012).
- NFR-006, NFR-008, NFR-009 supported.

## Open questions for the human
- Backend network and authN hop is not specified in the docs (ARCH-001 open item).
