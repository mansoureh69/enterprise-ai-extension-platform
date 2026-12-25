---
id: "ADR-011"
title: "Single-source version via importlib.metadata"
type: "adr"
status: "proposed"
version: "1.1"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-008"]
satisfies_fr: ["FR-002"]
evidence: "inferred"
---

# ADR-011: Single-source version via importlib.metadata

## Status
PROPOSED (unchanged in substance; reviewed 2026-12-20, not affected by the user's direction). The human accepts or redirects it at the Design sign-off.

## Context
`main.py` hardcodes `"0.1.0"`, duplicating `pyproject.toml` (US-012, FR-002). The two will drift. The version is exposed in service info; health endpoints are now unversioned (ADR-006) and do not carry it.

## Decision
We will read the version with `importlib.metadata.version("document-intelligence-ai")`, falling back to a clearly marked value (PROPOSAL: `"0.0.0+unknown"`, same value as CS-002) when the package is not installed.

## Alternatives considered
- Dynamic versioning or a generated `_version.py`: single source too, but uv_build support is UNVERIFIED (claimed poor; not re-checked against current docs), so it might mean changing backend (ADR-001).
- Keep both values plus a test asserting equality: no runtime change, but still two places to edit.

## Consequences
- Easier: bump once in `pyproject.toml`.
- Accepted cost: correct only when the package is installed (editable installs reflect metadata at install time and can be stale until `uv sync`); the fallback hides a broken install unless logged.
- Linked: FR-002, US-012, NFR-008.

## Open questions for the human
1. UNRESOLVED: fallback value (`0.0.0+unknown` is a proposal) and behaviour: use the fallback silently, log it, or fail loudly.
2. UNVERIFIED: uv_build dynamic-version support (see alternatives).
