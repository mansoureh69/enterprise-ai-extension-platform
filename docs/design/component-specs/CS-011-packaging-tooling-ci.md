---
id: "CS-011"
title: "Packaging, tooling and CI (cross-cutting)"
type: "component-spec"
status: "review"
version: "1.1"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: ["pyproject.toml", ".gitignore"]
planned_files: ["Dockerfile", ".github/workflows/ci.yml"]
satisfies_fr: ["FR-001", "FR-006"]
satisfies_nfr: ["NFR-001", "NFR-002", "NFR-003", "NFR-005", "NFR-009"]
constrained_by_adrs: ["ADR-001", "ADR-013", "ADR-014", "ADR-015"]
---

# CS-011: Packaging, tooling and CI (cross-cutting)

**Status:** PLANNED / PROPOSED. Added beyond the suggested list so NFR-001/002/003/005/009 map to a component.

## Description
Build, quality-gate and deployment artefacts around the package.

## Public Interface (proposed)
- `pyproject.toml`: add runtime deps `uvicorn` and `python-multipart` (versions to verify, DI-003/004); add `[tool.ruff]` (select E,F,I,UP,B), `[tool.pyright]`, `[tool.pytest.ini_options]` with `testpaths = ["tests"]`.
- `.gitignore`: ignore `local/` and `src/**/*.pdf`, with an exception for `tests/fixtures/*.pdf`. The personal PDF must be MOVED (not deleted) outside the repository by a human before any build or commit (NFR-005, ADR-013). Exact current path: `D:\Projects\source\document-intelligence-ai\src\document_intelligence_ai\docs\mansoureh-esmaeili-resume.pdf`. Agents never open, move or delete it.
- GitHub Actions (Linux runners only, e.g. `ubuntu-latest`; no Windows job unless a concrete compatibility requirement appears). FACT checked 2026-12-20: the repository has NO git remote and zero commits, so `.github/workflows/ci.yml` is written only after a GitHub remote exists and is confirmed; until then the same commands run locally as the gate. Steps: setup-uv, `uv sync --locked`, `ruff check`, `ruff format --check`, `pyright`, `pytest`, `uv build`, then a wheel/sdist listing check for `*.pdf`. Coverage 80% (`pytest --cov`, tool choice open) is an initial TARGET (proposal), not the only quality criterion; the explicit test categories in CS-003/006/007/009/010 are required independently.
- Dockerfile: multi-stage `python:3.12-slim`, `uv sync --locked --no-dev`, non-root user, environment-based configuration (CS-008, no secrets in the image), uvicorn entrypoint, `HEALTHCHECK` on `/health/live` (outside `/api/v1`), plus `.dockerignore`.

## Internal Data Structures
None.

## Key Algorithms
None. CI order: install, lint, format check, type check, tests, build, artefact check.

## Component Interactions
Gates CS-001..CS-010. The wheel-content check guards packaging.

## Errors
Any failing step fails the pipeline.

## Dependencies
uv, GitHub Actions, Docker (not runtime Python dependencies).

## Test Plan
Local gate now, CI run after a remote exists; a test or script asserting the built wheel and sdist contain no `.pdf`; container runs as non-root and `/health/live` answers.

## Traceability
| Requirement | Source |
|---|---|
| NFR-001 | `uv.lock`, `--locked`, Linux container |
| NFR-002 | ruff and pyright config |
| NFR-003 | local gate, then CI workflow (after a remote exists), `tests/` |
| NFR-005 | gitignore and wheel check |
| NFR-009 | Dockerfile, env config (CS-008) |
| FR-001 | `[project.scripts]` |
