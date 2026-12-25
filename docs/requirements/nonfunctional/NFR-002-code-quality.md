---
id: "NFR-002"
title: "Code quality: lint and type checking"
type: "nonfunctional"
category: "quality"
focus_track: "quality"
priority: "P1"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["pyproject.toml", "src/document_intelligence_ai/file_metadata.py", "src/document_intelligence_ai/main.py", "CLAUDE.md"]
test_files: []
verification_method: "static-analysis"
---

# NFR-002 Code quality: lint and type checking

**Focus track:** quality (ISO/IEC 25010 maintainability)
**Current status:** PARTIAL

## Requirement
All code SHALL be fully type-hinted, pass `ruff check` and `ruff format --check`, and pass `pyright` with zero errors, using tool configuration committed in `pyproject.toml`.

## Measurable criteria
| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | `uv run pyright` reports 0 errors | met | CLAUDE.md known state |
| 2 | `uv run ruff check` exits 0 | not met: 3 auto-fixable errors (e.g. UP017, use `datetime.UTC` in `file_metadata.py`) | CLAUDE.md known state |
| 3 | `[tool.ruff]` and `[tool.pyright]` present in `pyproject.toml` | not met (defaults only) | `pyproject.toml` |
| 4 | `uv run ruff format --check` exits 0 | unverified | n/a |

## Open questions
- Which ruff rule set and pyright mode (basic vs strict) is mandated? Docs give none.
