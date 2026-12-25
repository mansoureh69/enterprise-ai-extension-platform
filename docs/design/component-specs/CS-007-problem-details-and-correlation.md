---
id: "CS-007"
title: "RFC 9457 Problem Details, handlers and correlation id"
type: "component-spec"
status: "review"
version: "1.1"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: []
planned_files: ["src/document_intelligence_ai/errors.py", "src/document_intelligence_ai/api/errors.py"]
satisfies_fr: ["FR-006"]
satisfies_nfr: ["NFR-004", "NFR-006", "NFR-007"]
constrained_by_adrs: ["ADR-008", "ADR-012"]
---

# CS-007: RFC 9457 Problem Details, handlers and correlation id

**Status:** PLANNED, PROPOSED (ADR-008). Revised 2026-12-20 per user direction: the custom `{"error": {...}}` envelope is REJECTED and replaced by RFC 9457. The code-to-HTTP mapping is a proposal. File renamed from `CS-007-error-envelope-and-correlation.md`; id unchanged.

## Description
One `application/problem+json` contract for every 4xx/5xx, plus a correlation id propagated in and out. The response never exposes stack traces or internal detail.

## Public Interface (proposed)
- `errors.py` (framework-free): `DocumentError(ValueError)` with `code: ErrorCode`, `http_status` and a fixed safe `detail`; subclasses `UnsupportedFileType` (415), `FileTooLarge` (413), `InvalidFile` (400 or 422). Subclassing `ValueError` keeps the CLI contract (CS-004).
- `api/errors.py`: `register_exception_handlers(app: FastAPI) -> None` for `DocumentError`, `RequestValidationError` (`validation_error`, 422), `StarletteHTTPException` (404/405 etc.; OPEN: the closed `code` set has no member for these or for the 503 not-ready response, so their `code` is undecided) and `Exception` (`internal_error`, 500, generic detail).
- Body (`ProblemDetails`, CS-005), media type `application/problem+json`: standard members `type` (default `about:blank`), `title`, `status`, `detail`, `instance`; extension members `code` (closed set `file_too_large`, `unsupported_file_type`, `invalid_file`, `validation_error`, `internal_error`) and `correlation_id`.
- Correlation-id middleware (pure ASGI, so it also covers errors raised before routing): read inbound `X-Correlation-ID` only if it matches a bounded pattern (e.g. `^[A-Za-z0-9._-]{1,64}$`, proposal), else generate `uuid4().hex`; store in a `ContextVar` read by CS-009; set `X-Correlation-ID` on EVERY response (success and failure) and mirror it in the body as `correlation_id`.

## Internal Data Structures
`ContextVar[str]` for the id; table mapping `ErrorCode` to HTTP status and fixed title/detail strings.

## Key Algorithms
Specific handlers before the generic one. `detail` is always chosen from fixed strings per code, never built from exception text, paths, temp locations or library messages. `RequestValidationError.errors()` entries include submitted `input`/`ctx`; the handler reports at most the field location and a fixed message, never `input`. `OSError` maps to `invalid_file` or `internal_error` with a fixed detail, never `str(error)`. `instance` is the route template or omitted (never a raw path with ids, proposal). Traceback goes only to server logs via CS-009, and without filenames or content.

## Component Interactions
Installed by CS-006; raised from CS-010; id read by CS-009.

## Errors
Handlers must not raise; fall back to a hard-coded 500 problem document.

## Dependencies
`fastapi`/`starlette` (DI-001), `pydantic` (DI-002), stdlib `contextvars`, `uuid`, `re`. No third-party RFC 9457 library (none evaluated, UNVERIFIED).

## Test Plan (API error responses, explicit)
Matrix over 404, 405, 413, 415, unsupported type, `invalid_file`, validation error and a forced 500 (test-only route). For each: `Content-Type` is `application/problem+json`; body validates against `ProblemDetails` with `status` equal to the HTTP status; `code` is in the closed set (for 404/405 and 503 once their code is decided); `correlation_id` equals the `X-Correlation-ID` header; header present on success responses too. Inbound id echoed; hostile id (CRLF, oversized, non-ASCII) replaced. No stack traces: 500 body has no `Traceback`, file paths, module names, temp locations or exception text; validation body lacks the submitted secret; no `detail` contains an absolute path. Unhandled exception inside a handler still yields the hard-coded 500.

## Traceability
| Requirement | Source |
|---|---|
| FR-006.3 | handlers and Problem Details body |
| NFR-006.4 | codes and correlation id |
| NFR-007 | contextvar; no content in errors |
| NFR-004 | errors do not echo untrusted input |
