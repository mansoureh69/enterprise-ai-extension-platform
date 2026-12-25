---
id: "ADR-003"
title: "UTC ISO-8601 timestamps"
type: "adr"
status: "accepted"
version: "1.0"
created: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-006", "NFR-008"]
satisfies_fr: ["FR-002", "FR-003", "FR-005"]
evidence: "documented"
---

# ADR-003: UTC ISO-8601 timestamps

## Status
Accepted (retroactive record; `main.py` timestamp, `file_metadata.py` `created_at`/`modified_at`).

## Context
`get_service_info()` and `get_file_metadata()` emit timestamps as UTC ISO-8601 strings. These cross a language boundary to an ASP.NET Core backend (ENT-ADR-002/011), where ambiguous local times or epoch units are a common defect source.

## Decision
We will represent every timestamp the service emits as a timezone-aware UTC ISO-8601 string. Follow-up: replace `timezone.utc` with `datetime.UTC` (ruff UP017).

## Alternatives considered
- Local time: human friendly, but ambiguous across DST and hosts; rejected for a multi-host service.
- Epoch integers: compact and unambiguous, but seconds vs milliseconds confusion and unreadable in logs; weaker as an OpenAPI `date-time` format.

## Consequences
- Easier: Pydantic `datetime` fields map directly to OpenAPI `format: date-time`; .NET `DateTimeOffset` parses it.
- Accepted cost: `created_at` is `None` on Linux (no `st_birthtime`), so schemas must keep it Optional (ADR-007, ADR-010). No test locks the format yet.
- NFR-006, NFR-008 supported.

## Open questions for the human
None.
