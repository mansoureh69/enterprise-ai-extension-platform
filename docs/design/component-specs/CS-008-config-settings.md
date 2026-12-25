---
id: "CS-008"
title: "Configuration and settings"
type: "component-spec"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: []
planned_files: ["src/document_intelligence_ai/config.py"]
satisfies_fr: ["FR-006"]
satisfies_nfr: ["NFR-004", "NFR-009"]
constrained_by_adrs: ["ADR-009", "ADR-010", "ADR-015"]
---

# CS-008: Configuration and settings

**Status:** PLANNED, PROPOSED (ADR-015). Variable names and defaults are proposals; the 20 MiB limit is unvalidated.

## Description
Environment-driven configuration validated at startup. No secrets baked into images or code.

## Public Interface (proposed)
- `Settings(BaseModel, frozen=True)`: `max_upload_bytes: int = Field(default=20 * 1024 * 1024, ge=1)` (`DOCINTEL_MAX_UPLOAD_BYTES`), `allowed_types: frozenset[str]` (type names, default `{"pdf", "png"}`; whether this setting exists or the allow-list stays hard-coded as in ADR-009, CS-003 and CS-010 is OPEN; the magic table and MIME map are not configurable), `upload_tmp_dir: Path | None` (`DOCINTEL_UPLOAD_TMP_DIR`, default a private subdirectory of the system temp dir), `upload_ttl_seconds: int = Field(default=900, ge=1)` (`DOCINTEL_UPLOAD_TTL_SECONDS`; 15 min is a PROPOSAL), `log_level: Literal[...] = "INFO"`, `docs_enabled: bool`. The type allow-list stays PDF and PNG only initially.
- `load_settings(env: Mapping[str, str] = os.environ) -> Settings`: reads `DOCINTEL_`-prefixed variables, raises `ConfigError` on invalid input without echoing secret values.
- The app factory (CS-006) takes `Settings` explicitly for testability.

## Internal Data Structures
Frozen Pydantic model.

## Key Algorithms
`os.environ` lookup by prefix then Pydantic validation. This avoids adding `pydantic-settings`; that package is an optional alternative and its API is unverified here.

## Component Interactions
Read by CS-006, CS-009, CS-010.

## Errors
`ConfigError` makes the process exit non-zero with a message on stderr (fail fast).

## Dependencies
Stdlib `os`; `pydantic` (DI-002).

## Test Plan
Defaults; override via `monkeypatch.setenv`; invalid values (`0`, `abc`) fail explicitly; unrelated variables ignored; settings immutable.

## Traceability
| Requirement | Source |
|---|---|
| NFR-009 | `load_settings` validated at startup |
| NFR-004.4 | configurable size cap |
| FR-006 | limits used by the upload route |
