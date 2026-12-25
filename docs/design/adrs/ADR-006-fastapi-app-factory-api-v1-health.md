---
id: "ADR-006"
title: "FastAPI app factory, /api/v1 business router and unversioned health endpoints"
type: "adr"
status: "proposed"
version: "1.1"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-003", "NFR-006", "NFR-009"]
satisfies_fr: ["FR-006", "FR-002"]
evidence: "inferred"
---

# ADR-006: FastAPI app factory, /api/v1 business router and unversioned health endpoints

## Status
PROPOSED (revised 2026-12-20 per user direction). The human accepts or redirects it at the Design sign-off. Nothing built on it is final.

Status legend: ACCEPTED = decided; PROPOSED = awaiting sign-off; UNVERIFIED = third-party claim not checked against current docs; FUTURE = not part of this increment.

## Context
There is no FastAPI app today (`main.py` only returns a dict). ENT-ADR-011 requires OpenAPI under `/api/v1` for business endpoints. Orchestrator probes (Docker HEALTHCHECK, later Kubernetes) are infrastructure concerns, not part of the business contract, and should not move when the API version changes. The constant `status: "running"` in `get_service_info()` says nothing about readiness. Tests need an app they can build with different settings (NFR-003).

## Decision
We will expose `create_app()` in `api/app.py` that builds the app, loads settings, registers an `APIRouter` with prefix `/api/v1` for business endpoints, and adds handlers and middleware. Endpoints:
- `POST /api/v1/documents/metadata` (multipart, ADR-010) - versioned business endpoint.
- `GET /health/live` (always 200) and `GET /health/ready` (200 or 503) - OUTSIDE the versioned API, no `/api/v1` prefix. Readiness meaning for now (PROPOSAL): app started and configuration validated; no dependency checks until a DB/LLM exists (FUTURE).
Endpoints are plain `def` so FastAPI runs them in its threadpool. This route is distinct from the enterprise `/api/v1/documents/extractions` (LLM, roadmap week 4). FastAPI stays the framework (ADR-004, ACCEPTED).

## Alternatives considered
- Health under `/api/v1/health/*` (the earlier default of this ADR): one prefix, but probes would break on a `/api/v2` migration and mix infrastructure with the business contract; rejected, user chose unversioned health.
- Single module-level `app = FastAPI()`: least code, but tests cannot vary settings per test and import has side effects.
- A different framework: excluded by ADR-004.

## Consequences
- Easier: per-test apps with `TestClient`; probes are stable across API versions; one place to register handlers.
- Accepted cost: `/api/v1` becomes a public contract; a breaking change means `/api/v2` and a backend migration. Health endpoints are a second, unversioned contract surface (small, but still must stay stable). Readiness is nearly equal to liveness for now.
- Conflict with requirements: FR-006.1 in `docs/requirements` says health lives under `/api/v1`; the requirements text was NOT edited. See open questions.
- Linked: FR-006.1, FR-002, NFR-003, NFR-006, NFR-009. Related: ENT-ADR-011.

## Open questions for the human
Answered by the user and removed: health location (outside `/api/v1`), multipart vs path (multipart, ADR-010).
1. UNRESOLVED: FR-006.1 text says health under `/api/v1`; amend the requirement or accept the documented deviation?
2. UNRESOLVED: confirm the meaning of "ready" (proposal: started and config validated).
3. UNRESOLVED: are `/health/*` endpoints unauthenticated, and is the service network-reachable only from the backend? (auth between backend and this service is not designed.)
