---
id: "CS-005"
title: "Pydantic schemas"
type: "component-spec"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: []
planned_files: ["src/document_intelligence_ai/schemas.py"]
satisfies_fr: ["FR-005", "FR-006"]
satisfies_nfr: ["NFR-002", "NFR-008"]
constrained_by_adrs: ["ADR-004", "ADR-007", "ADR-008"]
---

# CS-005: Pydantic schemas

**Status:** PLANNED (roadmap week 2). Nothing imports `pydantic` today. All names and fields are proposals pending ADR-007.

## Description
Pydantic v2 models are the single source of the HTTP contract; FastAPI derives OpenAPI from them (DI-002, DI-006).

## Public Interface (proposed)
- `FileMetadata(BaseModel)` with `ConfigDict(extra="forbid", frozen=True)`: `name: str`, `extension: str`, `size_bytes: int = Field(ge=0)`, `is_supported: bool`, `mime_type: str | None`, `created_at: datetime | None`, `modified_at: datetime`. The API variant omits `path` (no server path ever reaches clients, CS-010) and sets `created_at` to null for uploads (proposal). Whether `name` echoes a sanitised client filename is an open assumption (logs never contain it); a CLI-compatible subclass adds `path: str` to keep FR-003's eight keys.
- `ServiceInfo`: `service`, `version`, `status`, `timestamp: datetime`.
- `Health`: `status` literal (`ok`, `ready`, `not_ready`; values open), optional `version`. Served at `/health/live` and `/health/ready`, outside `/api/v1`.
- `ErrorCode` (`StrEnum`, closed set: `file_too_large`, `unsupported_file_type`, `invalid_file`, `validation_error`, `internal_error`).
- `ProblemDetails` (RFC 9457, `application/problem+json`): `type: str` (default `"about:blank"`), `title: str`, `status: int`, `detail: str`, `instance: str | None`, plus extension members `code: ErrorCode` and `correlation_id: str`. `ConfigDict(extra="forbid")` so no unplanned member leaks. The earlier `ErrorEnvelope`/`ErrorBody` model is REJECTED (ADR-008) and not created.
- Optional `Document` model (FR-005.2, SHOULD): defer until a consumer exists.

## Internal Data Structures
Models only. Timestamp serialisation format (`+00:00` as in the dict, vs `Z`) must be decided and pinned by a test.

## Key Algorithms
Pydantic validation; `model_json_schema()` snapshot test against a committed file (ADR-007); `extract_metadata` (CS-003) builds `FileMetadata` itself; the CLI keeps the as-built dict path (`model_validate` only where a dict must be checked, e.g. tests).

## Component Interactions
Imported by CS-003 (`extract_metadata`), CS-006, CS-007, CS-010, optionally CS-004. A LEAF module: pure Pydantic models, imports neither `api/*`, `fastapi` nor `starlette`, so the core may import it (design-revision 2x).

## Errors
`pydantic.ValidationError` on construction (FR-005.1 AC-2). At the HTTP layer request failures become `RequestValidationError`, handled by CS-007.

## Dependencies
`pydantic>=2.14.4` (DI-002).

## Test Plan
Valid payload round-trips JSON; negative `size_bytes`, non-ISO timestamp and extra key each raise `ValidationError` (FR-005.1, .3); schema snapshot; every error in the CS-007 matrix validates against `ProblemDetails`; `ErrorCode` has exactly the five members.

## Traceability
| Requirement | Source |
|---|---|
| FR-005.1/2/3 | planned `schemas.py` |
| FR-006.2, .3, .4 | response and error models drive OpenAPI |
| NFR-008 | models kept separate from framework code |
