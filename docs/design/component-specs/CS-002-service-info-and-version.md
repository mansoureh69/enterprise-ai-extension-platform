---
id: "CS-002"
title: "Service info and version source"
type: "component-spec"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: ["src/document_intelligence_ai/main.py", "pyproject.toml"]
satisfies_fr: ["FR-002"]
satisfies_nfr: ["NFR-006", "NFR-008"]
constrained_by_adrs: ["ADR-003", "ADR-004", "ADR-011"]
---

# CS-002: Service info and version source

**Status:** as-built (`get_service_info`) plus planned change (single-source version).

## Description
Returns the service descriptor. A pure function in `main.py`; it is not an HTTP app despite the module name.

## Public Interface
As-built (`main.py:4-11`):
- `get_service_info() -> dict[str, str]` with keys `service` ("Document Intelligence"), `version` ("0.1.0", hardcoded at line 8, duplicating `pyproject.toml`), `status` ("running", constant), `timestamp` (`datetime.now(timezone.utc).isoformat()`, line 10).
- `__main__` guard (lines 14-15) prints the dict repr, not JSON.

Planned (proposal, ADR-011 is PROPOSED):
- `get_version() -> str` using `importlib.metadata.version("document-intelligence-ai")`; on `PackageNotFoundError` return a documented fallback (PROPOSAL `"0.0.0+unknown"`, same as ADR-011; the fallback value and whether it should instead fail loudly are OPEN).
- `get_service_info()` keeps its dict contract; the API (CS-006) wraps it in `ServiceInfo` (CS-005). `status` should come from readiness instead of a constant (NFR-006.3).
- Use `datetime.UTC` instead of `timezone.utc` (ruff UP017, ADR-003).

## Internal Data Structures
Plain `dict[str, str]`, no state.

## Key Algorithms
Aware-UTC `datetime.now` then `isoformat()` (ends `+00:00`). Version lookup is a metadata read, cacheable at import.

## Component Interactions
Called by CS-006. Must not import FastAPI (NFR-008).

## Errors
None today. Planned: `PackageNotFoundError` is absorbed into the fallback.

## Dependencies
Stdlib `datetime`; planned `importlib.metadata`.

## Test Plan
Key-set equality; `service` and `status` values; timestamp parses with zero offset and lies between before/after captures (FR-002.2); `python -m document_intelligence_ai.main` exits 0 (FR-002.3); version equals `tomllib`-parsed `pyproject.toml` version (FR-002.4); fallback via monkeypatched `importlib.metadata.version`.

## Traceability
| Requirement | Source |
|---|---|
| FR-002.1/2/3 | `main.py:4-15` |
| FR-002.4, NFR-008 | `main.py:8` (gap, fixed by ADR-011) |
| NFR-006.3 | `main.py:9` constant status (gap) |
