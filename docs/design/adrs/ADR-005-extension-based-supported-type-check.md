---
id: "ADR-005"
title: "Extension-based supported-type check (interim)"
type: "adr"
status: "superseded"
version: "1.1"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: "ADR-009"
satisfies_nfr: ["NFR-004"]
satisfies_fr: ["FR-003"]
evidence: "documented"
---

# ADR-005: Extension-based supported-type check (interim)

## Status
Superseded by ADR-009, as directed by the user (2026-12-20). CAVEAT: ADR-009 is itself still PROPOSED, so this supersession takes effect only when the human accepts ADR-009 at the Design sign-off. If ADR-009 is redirected, this ADR must be revisited. The original decision (retroactive record of `file_metadata.py:21-22`) remains an accurate description of the current code.

## Context
`is_supported` is true when the lowercased suffix is `.pdf` or `.png`; file content is never read. `mime_type` comes from `mimetypes` by name. This is fine for a local, trusted CLI (FR-003) but unsafe for uploaded bytes (NFR-004 #2, US-004, US-010).

## Decision
We recorded that supported types are decided by file extension only. (Historical; replaced by the layered validation in ADR-009. The extension check survives there only as the first of four layers.)

## Alternatives considered
- Magic-byte sniffing now: stronger, but out of scope for week 1 (metadata only); this became part of ADR-009.
- mimetypes only: same weakness, the extension decides.

## Consequences
- Easier: zero I/O beyond `stat`, trivial to test.
- Accepted cost: a hostile file renamed `.pdf` is reported as supported. This must not be exposed over HTTP; ADR-009 is the replacement.
- NFR-004 is NOT met by this decision.

## Open questions for the human
Accept ADR-009 so this supersession becomes final (UNRESOLVED until sign-off).
