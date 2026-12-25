---
id: "CS-001"
title: "Console entry point"
type: "component-spec"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: ["src/document_intelligence_ai/__init__.py", "pyproject.toml"]
satisfies_fr: ["FR-001"]
satisfies_nfr: ["NFR-002", "NFR-003"]
constrained_by_adrs: ["ADR-001"]
---

# CS-001: Console entry point

**Status:** as-built (placeholder). The numbering CS-001..CS-011 is a proposal. ADR ids refer to the local `docs/design/adrs/` series; `ENT-ADR-nnn` means the enterprise pack.

## Description
`document_intelligence_ai.main` is the target of the `document-intelligence-ai` console script. It prints a greeting and is the only content of `__init__.py`.

## Public Interface
- `main() -> None` (`src/document_intelligence_ai/__init__.py:1-2`): prints `Hello from document-intelligence-ai!` to stdout. No arguments, no return value.
- `pyproject.toml` `[project.scripts]`: `document-intelligence-ai = "document_intelligence_ai:main"`.

## Internal Data Structures
None.

## Key Algorithms
None (a single `print`).

## Component Interactions
No imports. Do not confuse with `main.py` (CS-002) or `file_metadata.main` (CS-004). Proposal: do not repurpose this `main` to start the API; run `uvicorn` from the Dockerfile (CS-011) or add a separate script.

## Errors
None raised.

## Dependencies
Builtins only.

## Test Plan (planned; no tests exist)
- `capsys`: `main()` prints exactly the greeting plus newline and returns `None` (FR-001.1).
- Subprocess `uv run document-intelligence-ai` exits 0; parse `[project.scripts]` with `tomllib` (FR-001.2).

## Traceability
| Requirement | Source |
|---|---|
| FR-001.1 | `__init__.py:1-2` |
| FR-001.2 | `pyproject.toml` `[project.scripts]` |
| NFR-002/003 | needs tests and lint config (CS-011) |
