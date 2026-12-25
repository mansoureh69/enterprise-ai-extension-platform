# Architecture Decision Records (local series)

Local ADRs use `ADR-nnn`. The enterprise pack in `enterprise-ai-architecture-docs/docs/decisions/` is a separate series, cited as `ENT-ADR-nnn`.

Revised 2026-12-20 per user direction (ADR-005..015). Nothing here is approved or committed; the human signs off.

## Status legend
- ACCEPTED: a decision already embodied in the code or accepted by the human (ADR-001..004).
- PROPOSED: a new decision awaiting Design sign-off (ADR-006..015). ADR-005 is marked `superseded` by ADR-009 at the user's request, but because ADR-009 is itself only proposed, the supersession is pending acceptance.
- UNVERIFIED: a third-party dependency or tool claim not checked against current documentation. Tagged `UNVERIFIED` inside each ADR.
- FUTURE: an implementation requirement that is not part of this increment (for example PDF structural validation, page-count validation, OpenTelemetry, remote CI). Tagged `FUTURE` inside each ADR.

| ADR | Title | Status | Supersedes | FR | NFR | Related ENT-ADR |
|-----|-------|--------|------------|----|-----|-----------------|
| [ADR-001](ADR-001-src-layout-uv-uv-build.md) | src layout with uv and uv_build | accepted | - | FR-001 | NFR-001, 008, 009 | 014 |
| [ADR-002](ADR-002-stdlib-first-pure-functions-separate-cli.md) | Stdlib-first pure functions, separate CLI main | accepted | - | FR-003, 004 | NFR-003, 006, 008 | - |
| [ADR-003](ADR-003-utc-iso-8601-timestamps.md) | UTC ISO-8601 timestamps | accepted | - | FR-002, 003, 005 | NFR-006, 008 | 011 |
| [ADR-004](ADR-004-fastapi-pydantic-behind-aspnet-core.md) | FastAPI + Pydantic v2 behind ASP.NET Core | accepted | - | FR-005, 006 | NFR-006, 008, 009 | 002, 003, 011 |
| [ADR-005](ADR-005-extension-based-supported-type-check.md) | Extension-based supported-type check (interim) | superseded by ADR-009 (pending ADR-009 acceptance) | - | FR-003 | NFR-004 (not met) | - |
| [ADR-006](ADR-006-fastapi-app-factory-api-v1-health.md) | App factory, /api/v1 business router, unversioned /health/* | proposed | - | FR-006, 002 | NFR-003, 006, 009 | 011 |
| [ADR-007](ADR-007-pydantic-single-contract-source.md) | Pydantic models as single contract source | proposed | - | FR-005, 006 | NFR-006, 008 | 011 |
| [ADR-008](ADR-008-error-envelope-codes-correlation-id.md) | RFC 9457 Problem Details, codes, correlation id | proposed | - | FR-006 | NFR-004, 006, 007 | 011 |
| [ADR-009](ADR-009-content-based-validation-size-limits.md) | Layered validation (PDF/PNG only) and size limits | proposed | ADR-005 | FR-003, 006 | NFR-004, 006 | - |
| [ADR-010](ADR-010-temporary-upload-handling.md) | Multipart upload to private temp storage, cleanup, orphan sweep | proposed | - | FR-003, 006 | NFR-004, 005, 006, 007 | - |
| [ADR-011](ADR-011-single-source-version-importlib-metadata.md) | Single-source version via importlib.metadata | proposed | - | FR-002 | NFR-008 | - |
| [ADR-012](ADR-012-structured-logging-no-document-content.md) | Structured JSON logging, no filenames or content | proposed | - | FR-006 | NFR-004, 006, 007 | 013 |
| [ADR-013](ADR-013-personal-files-out-of-package.md) | Personal files out of package and repo (move, never delete) | proposed | - | FR-006 | NFR-005, 009 | - |
| [ADR-014](ADR-014-tooling-config-and-ci.md) | Tooling, test strategy, Linux CI plan | proposed | - | FR-001 | NFR-001, 002, 003, 004, 005 | 014 |
| [ADR-015](ADR-015-container-and-env-config.md) | Container image and env-driven config | proposed | - | FR-006 | NFR-001, 004, 009 | 014 |

ADR-005 is `superseded` with `superseded_by: "ADR-009"` per the user's instruction. Caveat: ADR-009 is `proposed`; if the human redirects it, ADR-005's status must be revisited.

Note: ADR-006, 008, 009, 010, 012, 014 keep their original file-name slugs although their titles were revised, so existing cross-references remain valid.

## Writing a new ADR
Copy any file here, take the next free number, and keep the five Nygard sections (Status, Context, Decision, Consequences, plus the frontmatter) from Michael Nygard, "Documenting Architecture Decisions" (2011). One decision per ADR. Record real alternatives and the cost accepted. A decision already in the code is `accepted`; a new decision is `proposed` until the human accepts it. Never renumber: supersede instead.
