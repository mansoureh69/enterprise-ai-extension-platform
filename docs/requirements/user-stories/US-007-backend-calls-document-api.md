---
id: "US-007"
title: "Enterprise backend calls the document API"
type: "user-story"
priority: "P1"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Enterprise backend (ASP.NET) calling the API"
implements_fr: ["FR-006", "FR-005"]
implements_nfr: ["NFR-006", "NFR-004"]
test_files: []
epic: "api-contract"
implementation_status: "planned"
---

# US-007: Enterprise backend calls the document API

PLANNED (roadmap week 3). Not implemented; the service is not a FastAPI app yet. The AI service must not mutate workflow state (owned by the ASP.NET backend).

## Story
As an **enterprise backend (ASP.NET)**, I want **a versioned HTTP API under `/api/v1` with a stable error contract**, so that **I can submit documents and handle failures programmatically**.

## Acceptance Criteria
- [ ] AC-1: Given a valid request, when I call the document endpoint under `/api/v1`, then I receive a schema-validated JSON response.
- [ ] AC-2: Given an invalid request, when I call the API, then I receive a 4xx response with the stable error envelope (code, message, correlation id) and no stack trace.
- [ ] AC-3: Given an oversized or unsupported document, when submitted, then it is rejected with a distinct error code.
- [ ] AC-4: Given the running service, when I fetch the OpenAPI document, then it describes all `/api/v1` routes.
- [ ] AC-5: Given any request, then the service does not change tenant, job, approval or audit state.

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1 to AC-4 | (planned) | FastAPI TestClient (httpx) API tests |
| AC-5 | (planned) | Contract test: no workflow-state endpoints |
