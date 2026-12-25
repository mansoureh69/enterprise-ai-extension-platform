---
id: "ADR-012"
title: "Structured JSON logging without filenames or document content"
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

# ADR-012: Structured JSON logging without filenames or document content

## Status
PROPOSED (revised 2026-12-20 per user direction). The human accepts or redirects it at the Design sign-off.

## Context
The service handles untrusted documents and must never log secrets or raw content (CLAUDE.md, NFR-007). Filenames are client-controlled and can themselves be sensitive or hostile (path-like, control characters). The backend needs to join its audit trail with our requests (ARCH-001 B3, B5). OpenTelemetry is on the enterprise roadmap but deferred (ENT-ADR-013).

## Decision
We will use stdlib `logging` with a small JSON formatter and a `contextvars` correlation id (ADR-008). Each request produces structured JSON log records whose request-specific fields are exactly: `correlation_id`, HTTP `method`, `route` (the route template such as `/api/v1/documents/metadata`, not the raw path with ids), `status` (HTTP status code), and `duration_ms` (request duration). The formatter adds only the envelope fields `timestamp`, `level`, `logger` and `message` (a fixed string; CS-009). We will NOT log original filenames, uploaded content, or sensitive user data anywhere (including exception messages and cleanup-failure logs, ADR-010). The earlier idea of logging extension and size is removed unless the user asks later. A test injects a secret, a document body and a distinctive filename and asserts none appear in logs or error responses. Upload security assumptions and resource limits are documented in the architecture overview (that document is maintained separately).

## Alternatives considered
- `structlog`: nicer API and processors, but a new dependency for what a small formatter covers (UNVERIFIED claim about size; not prototyped).
- OpenTelemetry now: the target (ENT-ADR-013, FUTURE for this service), but needs a collector and the roadmap puts it later.
- Log extension and size for debugging (earlier proposal): removed per user direction; may be re-added later on request.

## Consequences
- Easier: no new dependency; the leak test is a durable guard; minimal, predictable log schema.
- Accepted cost: hand-rolled formatter to maintain and a later migration to OTel; debugging upload problems has less context (only correlation id, method, route, status, duration_ms); unhandled exception logging must be configured to avoid emitting messages that embed paths or filenames.
- Linked: FR-006, NFR-007, NFR-004, NFR-006. Related: ENT-ADR-013.

## Open questions for the human
Answered by the user and removed: is the client filename sensitive (yes, never logged); log fields (fixed list above).
1. UNRESOLVED: log retention and where logs ship (FUTURE, tied to ENT-ADR-013).
2. UNRESOLVED: how exception tracebacks are logged internally (stack traces are never sent to clients; whether they appear in server logs, scrubbed of paths and filenames, is not decided).
3. UNRESOLVED: security assumptions to document: auth between backend and this service, network position, resource limits.
