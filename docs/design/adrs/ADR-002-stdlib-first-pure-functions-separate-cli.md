---
id: "ADR-002"
title: "Stdlib-first small pure functions with a separate CLI main"
type: "adr"
status: "accepted"
version: "1.0"
created: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-003", "NFR-006", "NFR-008"]
satisfies_fr: ["FR-003", "FR-004"]
evidence: "documented"
---

# ADR-002: Stdlib-first small pure functions with a separate CLI main

## Status
Accepted (retroactive record; see `file_metadata.py`, `main.py`).

## Context
The as-built code is `get_file_metadata(path)` and `get_service_info()`, plain functions on `pathlib`, `mimetypes`, `stat` and `datetime`, with an argparse `main()` under an `if __name__ == "__main__"` guard (CLAUDE.md conventions). The core is I/O-light and has no framework imports, which keeps it testable with `tmp_path` (NFR-003) and reusable behind the API (FR-006).

## Decision
We will keep core logic as small, typed, framework-free functions on the standard library, and keep each CLI as a separate `main()` that only parses arguments, calls the core and formats output. The core must never import `fastapi` or the `api` package.

## Alternatives considered
- Service or manager classes (for example `MetadataExtractor`): easier to inject config later, but adds state and ceremony for two functions; can be introduced when config exists (ADR-015).
- Putting logic inside the CLI or route handler: fewer files, but untestable without argparse or HTTP and blocks reuse.
- Third-party libs (`python-magic`, `pathlib` wrappers): see ADR-009 for content sniffing; not needed for stat and mimetypes.

## Consequences
- Easier: trivial unit tests, no mocking, core reusable from CLI and API.
- Harder / accepted cost: `OSError` and `ValueError` propagate to callers, so every boundary must map them (CLI exits 1 today; the API needs ADR-008 handlers). The returned `dict` is untyped until ADR-007.
- NFR-003, NFR-006, NFR-008 satisfied; dependency rule recorded in ARCH-001.

## Open questions for the human
None.
