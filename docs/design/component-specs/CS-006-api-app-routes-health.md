---
id: "CS-006"
title: "API app factory, routes and health"
type: "component-spec"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: []
planned_files: ["src/document_intelligence_ai/api/app.py", "src/document_intelligence_ai/api/routes.py", "src/document_intelligence_ai/api/health.py"]
satisfies_fr: ["FR-006", "FR-002"]
satisfies_nfr: ["NFR-003", "NFR-006", "NFR-009"]
constrained_by_adrs: ["ADR-004", "ADR-006", "ADR-007", "ADR-008", "ADR-012", "ADR-015"]
---

# CS-006: API app factory, routes and health

**Status:** PLANNED (roadmap week 3), PROPOSED pending ADR-006. Paths and status codes are proposals; nothing exists in code.

## Description
A stateless, synchronous FastAPI app behind the ASP.NET Core backend. It must NOT mutate workflow state (ENT-ADR-002/003). It is distinct from the enterprise `/api/v1/documents/extractions` route (LLM extraction, week 4).

## Public Interface (proposed)
- `create_app(settings: Settings | None = None) -> FastAPI`: builds the app, includes the business router at prefix `/api/v1` and the health router with NO prefix, installs middleware (CS-009, CS-007) and exception handlers (CS-007), validates settings (CS-008). `create_app()` in `api/app.py` is the composition root and the only module that imports `TempDirUploadStore` (CS-010) and injects it as the `UploadStore`; `api/routes.py` and `api/uploads.py` never import it.
- Two routers:
  - Health router (no prefix, outside the versioned API; ADR-006 PROPOSED): `GET /health/live` returns 200 `Health` always; `GET /health/ready` returns 200 `Health` when the app has started and config is validated (proposal), otherwise 503 as `application/problem+json` (shape per CS-007).
  - Business router `APIRouter(prefix="/api/v1")`: `POST /api/v1/documents/metadata`, multipart field `file: UploadFile`, returns 200 `FileMetadata`. Plain `def` so it runs in the threadpool (blocking file I/O). The route depends only on the CS-010 upload-handling interface, never on temp-file paths or the storage implementation.
  - OpenAPI at FastAPI defaults (`/openapi.json`); whether `/docs` is on in production is open. Business routes declare `responses=` with `ProblemDetails` (media type `application/problem+json`) for 4xx/5xx. OPEN: whether `/health/*` appears in the published OpenAPI snapshot (e.g. via `include_in_schema`) is undecided, as is whether `/docs` is enabled in production.
- Entry: `uvicorn document_intelligence_ai.api.app:create_app --factory`.
- Optional `GET /api/v1/info` returning `ServiceInfo` (open; may fold into health).

## Internal Data Structures
`app.state.settings`, `app.state.ready: bool`. No persistence.

## Key Algorithms
Request flow: correlation-id and logging middleware, routing, multipart parse, CS-010 pipeline, CS-003, `FileMetadata` response. Readiness means startup finished and settings valid; no DB or LLM exists yet.

## Component Interactions
Uses CS-002, 003, 005, 007, 008, 009, 010. Consumed by the ASP.NET backend through the OpenAPI contract (DI-006). Dependency rule: api imports core, never the reverse.

## Errors
All through the CS-007 RFC 9457 Problem Details handler. Proposed mapping: 413 file_too_large, 415 unsupported_file_type, 400 or 422 invalid_file, 422 validation_error, 500 internal_error (proposal).

## Dependencies
`fastapi` (DI-001), `pydantic` (DI-002), `uvicorn` (DI-003, not in manifest), `python-multipart` (DI-004, not in manifest).

## Test Plan
`fastapi.testclient.TestClient` (uses `httpx`, already a dev dependency): `GET /health/live` 200 JSON; `GET /health/ready` 200 and 503 by toggling `app.state.ready`; `/api/v1/health/*` returns 404 (FR-006.1 text mismatch, see Traceability); valid PDF/PNG gives 200, schema-valid, no `path` (006.2); text-as-PDF gives a 4xx problem+json; `/openapi.json` lists all `/api/v1` paths and matches a committed snapshot (006.4; whether the snapshot includes the health paths is open); two apps with different settings do not interfere; no write or workflow routes exist.

## Traceability
| Requirement | Source |
|---|---|
| FR-006.1 | health routes at `/health/live` and `/health/ready`. MISMATCH: FR-006.1 text places health under `/api/v1`; requirements not edited, flagged as an unresolved assumption |
| FR-006.2 | metadata route |
| FR-006.4 | FastAPI OpenAPI plus snapshot test |
| FR-002 | `ServiceInfo` reuse |
| NFR-009 | readiness, factory, env config |
| NFR-006 | Problem Details via CS-007 |
