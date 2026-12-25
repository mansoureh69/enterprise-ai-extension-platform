---
id: "ADR-007"
title: "Pydantic models as the single contract source"
type: "adr"
status: "proposed"
version: "1.1"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-006", "NFR-008"]
satisfies_fr: ["FR-005", "FR-006"]
evidence: "inferred"
---

# ADR-007: Pydantic models as the single contract source

## Status
PROPOSED (re-confirmed 2026-12-20 per user direction: keep Pydantic as the contract, keep generated OpenAPI and snapshot testing). The human accepts or redirects it at the Design sign-off.

## Context
`get_file_metadata` returns an untyped `dict[str, str | int | bool | None]`. FR-005 requires validated schemas; FR-006.4 requires OpenAPI; the ASP.NET backend consumes the contract (DI-006, ENT-ADR-011). Two hand-maintained descriptions (code and spec) drift.

## Decision
We will define request and response shapes once as Pydantic v2 models in `schemas.py` (`FileMetadata`, `ServiceInfo`, `Health`, `ProblemDetails` per ADR-008), and publish the FastAPI-generated OpenAPI as the contract. Models are `frozen` and, as a proposal, `extra="forbid"`; `size_bytes` has `ge=0`. The upload response (`FileMetadata`) has no `path` field and `created_at` is omitted or null for uploads (ADR-010, PROPOSAL). The OpenAPI document covers the `/api/v1` business endpoints and the Problem Details error schema. OPEN: whether the unversioned `/health/*` endpoints appear in the published OpenAPI snapshot (and whether `/docs` is enabled in production) is undecided. A contract test diffs the generated OpenAPI against a committed snapshot.

## Alternatives considered
- Hand-written OpenAPI first, code generated or checked against it: best for several consumers, but a second source of truth for a one-service, one-consumer setup.
- dataclasses or TypedDict plus manual JSON Schema: no new runtime concept, but no validation and no automatic spec.

## Consequences
- Easier: one definition drives validation, docs and the snapshot test.
- Accepted cost: contract tied to Pydantic and FastAPI versions (spec output can change on upgrade; UNVERIFIED claim that the generated spec is stable across minor versions); snapshot must be regenerated deliberately. CLI output stays byte-compatible with the current `json.dumps(..., indent=2)` format (FR-004.1 AC-2); how it is produced internally is open, and a CLI-compatibility test is required.
- Linked: FR-005, FR-006.4, US-006, NFR-006, NFR-008. Related: ENT-ADR-011.

## Open questions for the human
1. UNRESOLVED: `extra="forbid"` on responses too, or only requests?
2. UNRESOLVED: generate a typed ASP.NET client from the spec (FUTURE)?
3. UNRESOLVED: does the response echo a sanitized client filename (`name`)? See ADR-010.
4. UNRESOLVED: are `/health/*` in the published OpenAPI snapshot, and is `/docs` enabled in production?
5. UNRESOLVED: how the CLI produces its byte-compatible output (as-built `json.dumps` vs a model).
