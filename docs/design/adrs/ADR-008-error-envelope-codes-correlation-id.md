---
id: "ADR-008"
title: "RFC 9457 Problem Details errors with application codes and correlation id"
type: "adr"
status: "proposed"
version: "1.1"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-004", "NFR-006", "NFR-007"]
satisfies_fr: ["FR-006"]
evidence: "inferred"
---

# ADR-008: RFC 9457 Problem Details errors with application codes and correlation id

(File name keeps the original `error-envelope` slug so existing cross-references stay valid; the decision is no longer a custom envelope.)

## Status
PROPOSED (revised 2026-12-20: the user replaced the earlier custom error format with RFC 9457). The human accepts or redirects it at the Design sign-off.

## Context
Core errors are bare `ValueError`/`OSError` whose messages embed the absolute path (`file_metadata.py:15`). FastAPI's default is `{"detail": ...}`, which differs per error source. The backend needs stable codes to branch on and a correlation id to join audit trails (NFR-006, NFR-007; ARCH-001 B2). RFC 9457 (Problem Details for HTTP APIs, obsoletes RFC 7807) is a published standard with client tooling.

## Decision
We will return every error as `application/problem+json` per RFC 9457 with members `type`, `title`, `status`, `detail`, `instance`, plus two extension members: `code` (application error code, closed set: `file_too_large`, `unsupported_file_type`, `invalid_file`, `validation_error`, `internal_error`) and `correlation_id`. HTTP mapping is a PROPOSAL: file_too_large 413, unsupported_file_type 415, invalid_file 400 or 422, validation_error 422, internal_error 500. `X-Correlation-ID` is accepted from the request or generated, and echoed as a response header on EVERY response (success and error). The 500 and all other handlers never expose stack traces or internal implementation detail (server paths, temp locations, library exception messages); `detail` is a fixed, generic or sanitised string, and 500 uses a generic detail. Typed domain exceptions live in `errors.py`; handlers map `ValueError`/`OSError`/`RequestValidationError`.

## Alternatives considered
- Custom envelope `{"error": {"code", "message", "correlation_id"}}` (the earlier proposal of this ADR): carries the same fields, but is non-standard and needs bespoke client handling; rejected by the user in favour of the standard.
- FastAPI default `{"detail"}`: rejected; inconsistent shapes and may echo input.

## Consequences
- Easier: standard media type, one parse path in the backend, contract tests per code and a no-leak test across all handlers.
- Accepted cost: custom exception handlers still needed to emit Problem Details and to override FastAPI's validation error shape; the `code` set and extension names become public contract (adding is fine, renaming is breaking); `type` URIs need a convention (PROPOSAL: relative or `about:blank` for now).
- Linked: FR-006.3, NFR-004, NFR-006, NFR-007. Related: ENT-ADR-011.
- Required tests (FUTURE until Develop): RFC 9457 shape, `X-Correlation-ID` present on success and error, no stack trace or path in any error body (ADR-014).

## Open questions for the human
Answered by the user and removed: custom envelope vs RFC 9457 (RFC 9457 chosen).
1. UNRESOLVED: final HTTP mapping (proposal above), including 400 vs 422 for invalid_file and validation_error.
2. UNRESOLVED: `type` URI convention (`about:blank` vs `urn:` or documented URL).
3. UNRESOLVED: validation of an inbound `X-Correlation-ID` (max length and charset, to prevent log injection); proposal: accept only a bounded safe pattern, else generate.
