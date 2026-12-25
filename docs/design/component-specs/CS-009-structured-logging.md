---
id: "CS-009"
title: "Structured logging"
type: "component-spec"
status: "review"
version: "1.1"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: []
planned_files: ["src/document_intelligence_ai/logging_config.py"]
satisfies_fr: ["FR-006"]
satisfies_nfr: ["NFR-007"]
constrained_by_adrs: ["ADR-012"]
---

# CS-009: Structured logging

**Status:** PLANNED, PROPOSED (ADR-012). OpenTelemetry is deferred (ENT-ADR-013). Revised 2026-12-20: the request-log field set is exactly the five fields below.

## Description
JSON logs through stdlib `logging`. Never original filenames, uploaded content, secrets or other sensitive user data.

## Public Interface (proposed)
- `configure_logging(level: str) -> None`: installs a handler with a hand-rolled `JsonFormatter`.
- Request log line (one per request, from the middleware installed by CS-006) contains exactly: `correlation_id` (CS-007 contextvar), `method` (HTTP method), `route` (the route TEMPLATE such as `/api/v1/documents/metadata`, never the raw path or query string; unmatched requests log a fixed placeholder such as `"unmatched"`), `status` (status code), `duration_ms` (request duration). The formatter also emits the envelope fields `timestamp` (UTC ISO-8601), `level`, `logger`, `message` (fixed string, e.g. `"request"`).
- Extension and size logging from the earlier digest is removed. `tenant_id` and `job_id` (NFR-007) are added only when the backend sends them (header names unspecified, open).

## Internal Data Structures
Shared `ContextVar`; field allow-list.

## Key Algorithms
The formatter builds its dict from the allow-list only, so an accidental `extra=` payload is dropped. Application code never passes filenames, bodies or exception messages that might embed them; unexpected-exception logging records exception class and a stack with frames only if scrubbed (open: stack traces in server logs may contain local paths but not filenames or content; proposal is to log class name and correlation_id only).

## Component Interactions
Reads CS-007 id and CS-008 level; used by CS-006, CS-007 and CS-010 (cleanup failures are logged without filename).

## Errors
Formatter failure falls back to a fixed message and never breaks the request.

## Dependencies
Stdlib `logging`, `json`, `contextvars`, `datetime`.

## Test Plan (log-leak, explicit)
Capture log output: every line is JSON and every request line carries exactly the five request fields (plus the formatter envelope fields). Inject a secret (header and query), an upload whose body contains a unique marker, and a distinctive client filename (e.g. `secret-resume-MARKER.pdf`); run success, 4xx, 413 and forced-500 requests; assert none of secret, body marker or filename appears in any log line or any error response. Unknown extras dropped; level honoured; `route` is the template for a parameterised route and for 404.

## Traceability
| Requirement | Source |
|---|---|
| NFR-007.1 | JSON formatter and middleware |
| NFR-007.2 | allow-list and injection test |
| NFR-007.3 | not covered (OTel deferred) |
