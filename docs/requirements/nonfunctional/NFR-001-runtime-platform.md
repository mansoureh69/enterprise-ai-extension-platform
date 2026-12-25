---
id: "NFR-001"
title: "Runtime platform and reproducible installs"
type: "nonfunctional"
category: "compatibility"
focus_track: "quality"
priority: "P1"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["pyproject.toml", ".python-version", "uv.lock", ".vscode/", "enterprise-ai-architecture-docs/docs/technology-constitution.md"]
test_files: []
verification_method: "ci-matrix"
---

# NFR-001 Runtime platform and reproducible installs

**Focus track:** quality (ISO/IEC 25010 portability/compatibility)
**Current status:** PARTIAL (see per-criterion status)

## Requirement
The service SHALL run on Python 3.12+, install reproducibly from `uv.lock`, and target a Linux container (ADR-014).

## Measurable criteria
| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | `requires-python >=3.12` and `.python-version` = 3.12 | met | `pyproject.toml`, `.python-version` |
| 2 | `uv sync --frozen` succeeds from `uv.lock` on a clean checkout | partial: lockfile exists, not verified in CI; manifest deps are floor-only (`>=`), while constitution section 2 says versions must be pinned and reviewed | `pyproject.toml`, `uv.lock` |
| 3 | Build backend bounded (`uv_build>=0.12.17,<0.13.0`) | met | `pyproject.toml` |
| 4 | Test suite passes on Linux container image | target-only (no Dockerfile, no CI) | deployment-architecture.md |
| 5 | Editor uses the uv `.venv`, not system Python | not met (`.vscode` points at system Python) | `.vscode/` |

## Known platform caveat
`created_at` in file metadata is `None` on Linux (no `st_birthtime`); behavior differs from Windows/macOS. Consumers must tolerate `None` (see FR-003).

## Open questions
- Exact pinning policy for runtime deps (exact pins vs lockfile-only)?
- Supported OS matrix beyond Linux container and Windows dev hosts?
