---
id: "ADR-001"
title: "src layout with uv and the uv_build backend"
type: "adr"
status: "accepted"
version: "1.0"
created: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-001", "NFR-008", "NFR-009"]
satisfies_fr: ["FR-001"]
evidence: "documented"
---

# ADR-001: src layout with uv and the uv_build backend

## Status
Accepted (retroactive record of what `pyproject.toml`, `uv.lock` and `src/` already embody).

## Context
The repo is a Python 3.12 package under `src/document_intelligence_ai/` with a `uv.lock`, a `[build-system]` using `uv_build` (pinned below 0.13) and a console script (`pyproject.toml`). CLAUDE.md names `uv sync`, `uv build` and `uv run` as the workflow. NFR-001 needs reproducible installs; NFR-009 needs a buildable wheel. Related: ENT-ADR-014 (Docker/CI baseline).

## Decision
We will keep the `src/` layout, manage the environment and lockfile with `uv`, and build with `uv_build`. CI and the container image install with `uv sync --locked`.

## Alternatives considered
- hatchling: mature, rich include/exclude and dynamic version support. Rejected for now because uv_build is already in place and needs no config for a pure-Python package; revisit if dynamic versioning (see ADR-011) or build hooks become necessary.
- setuptools plus pip-tools: most familiar, but two tools (resolver and builder), no single lockfile workflow, slower.
- poetry: single tool with lockfile, but a second, heavier workflow than uv and a non-standard `[tool.poetry]` table historically.

## Consequences
- Easier: one tool for env, lock, run and build; fast reproducible CI (`--locked`); src layout prevents importing the uncommitted source tree by accident.
- Harder / accepted cost: lock-in to the uv toolchain, manual bumps of the `uv_build` upper bound, and `.vscode` currently points at the system Python rather than the uv `.venv`. uv_build includes everything under the package dir by default, which is why ADR-013 is needed for the resume PDF.
- NFR-001, NFR-008, NFR-009 satisfied.

## Open questions for the human
None blocking.
