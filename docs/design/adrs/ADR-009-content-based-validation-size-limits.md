---
id: "ADR-009"
title: "Layered file validation (PDF and PNG only) and size limits"
type: "adr"
status: "proposed"
version: "1.1"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
supersedes: ["ADR-005"]
superseded_by: ""
satisfies_nfr: ["NFR-004", "NFR-006"]
satisfies_fr: ["FR-003", "FR-006"]
evidence: "inferred"
---

# ADR-009: Layered file validation (PDF and PNG only) and size limits

(File name keeps the original slug so cross-references stay valid.)

## Status
PROPOSED (revised 2026-12-20 per user direction). The human accepts or redirects it at the Design sign-off. It supersedes ADR-005; ADR-005 is already marked `superseded` per the user's instruction, so that supersession is pending acceptance of this ADR (see open questions).

## Context
ADR-005 decides support by extension and never reads content. Over HTTP, bytes and filename are attacker-controlled (NFR-004, US-004, US-010, ARCH-001 B4). There is no document parser in this phase, so exposure is limited to type confusion and resource exhaustion.

## Decision
We will initially support PDF and PNG ONLY, and validate in four layers, all of which must agree:
1. Extension: `.pdf` or `.png` (case-insensitive).
2. Declared MIME type (request `Content-Type` of the part): `application/pdf` or `image/png`.
3. Magic bytes: `%PDF-` or `\x89PNG\r\n\x1a\n`.
4. File size: cap enforced twice (early on `Content-Length`, and by counting bytes while streaming, ADR-010).
If the layers disagree the upload is rejected (PROPOSAL: `unsupported_file_type` when extension/MIME is outside the allow-list, `invalid_file` when the types are allowed but disagree with each other or the magic bytes; codes per ADR-008). `mime_type` in the response is derived from the detected type, not the name.

Magic-byte validation is NOT proof of document validity: a malformed or hostile file with the right first bytes still passes. This ADR does not claim otherwise.

FUTURE (not implemented, not a current requirement):
- Real PDF structural validation once a parser is introduced. The parser choice is not decided and not evaluated (UNVERIFIED); a parser is itself an attack surface and needs its own ADR.
- Page-count validation. The earlier "100 pages" figure is withdrawn as a current limit and retained only as a FUTURE idea.

PROPOSAL, unvalidated against real documents: max upload 20 MiB, configurable via `DOCINTEL_` env (ADR-015). The API never accepts filesystem paths from clients (decided by the user; see ADR-010).

## Alternatives considered
- Extension only (ADR-005): rejected, trivially spoofed.
- `python-magic` (libmagic): broad detection, but a native dependency that complicates the slim image and Windows dev (UNVERIFIED claim, not re-checked); rejected now.
- `filetype` (pure Python): possible later if more types are added; not needed for two signatures.
- Full parse (for example `pypdf`) now: strongest check, but adds a parser attack surface before any feature needs it; deferred (FUTURE).
- Page-count limit now: needs a parser; deferred (FUTURE).

## Consequences
- Easier: renamed or mislabeled files are rejected; memory is bounded; the rule set is small and testable.
- Accepted cost: a malformed file with the right magic bytes still passes; no structural or page-count check yet; limits may be wrong for real documents; declared MIME is client-controlled, so it is a consistency check, not a security control.
- Linked: FR-003, FR-006, NFR-004, US-004, US-010.
- Required tests (ADR-014): spoofed extension, spoofed MIME, mismatched layers, polyglot-style content, truncated and malformed PDF/PNG, oversized.

## Open questions for the human
Answered by the user and removed: PDF and PNG only; no filesystem paths; page count is FUTURE.
1. UNRESOLVED: accept this ADR so ADR-005's supersession is final.
2. UNRESOLVED: numeric size cap (20 MiB is a proposal).
3. UNRESOLVED: exact error code and HTTP status when layers disagree (proposal above).
4. UNRESOLVED: whether a missing or generic `Content-Type` (for example `application/octet-stream`) is rejected or tolerated (proposal: reject).
5. UNRESOLVED: when and which PDF parser is introduced (FUTURE).
