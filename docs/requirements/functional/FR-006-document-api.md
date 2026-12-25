---
id: "FR-006"
title: "Document API under /api/v1"
type: "functional"
priority: "P1"
status: "draft"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: []
test_files: []
depends_on: ["FR-003", "FR-005"]
implements: ["US-007", "US-008", "US-010"]
---

# FR-006: Document API under /api/v1

**Implementation status:** planned (roadmap week 3). Not implemented: no FastAPI app exists; `fastapi` is declared but never imported.

## Description
A FastAPI service exposing OpenAPI-documented endpoints under `/api/v1` (ADR-011). The service SHALL NOT mutate workflow state (owned by the ASP.NET Core system, ADR-002).

## Requirements

### FR-006.1: Health and readiness
The API SHALL expose liveness and readiness endpoints under `/api/v1`.

**Acceptance Criteria:**
- AC-1: A liveness request returns HTTP 200 with a JSON body.
- AC-2: Readiness returns 200 when ready and 503 otherwise.

### FR-006.2: Document metadata endpoint
The API SHALL accept a document and return FR-005 validated metadata.

**Acceptance Criteria:**
- AC-1: A valid PDF or PNG returns 200 with a schema-valid body.
- AC-2: An unsupported or invalid payload returns a 4xx error envelope (FR-006.3).

### FR-006.3: Stable error contract
Errors SHALL use one JSON envelope with a stable machine-readable code and message, and SHALL NOT include raw document content or secrets (NFR-006, NFR-007).

**Acceptance Criteria:**
- AC-1: Every 4xx/5xx response from a test matrix matches the envelope schema.

### FR-006.4: OpenAPI
The API SHALL publish an OpenAPI document covering all endpoints.

**Acceptance Criteria:**
- AC-1: The OpenAPI JSON is served, and all `/api/v1` routes appear in it.

## Traceability
| Sub-req | Test file | Source reference |
|---------|-----------|-----------------|
| FR-006.1 | planned (httpx test client) | none yet |
| FR-006.2 | planned | none yet |
| FR-006.3 | planned | none yet |
| FR-006.4 | planned | none yet |
