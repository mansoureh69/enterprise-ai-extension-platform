---
id: "NFR-008"
title: "Maintainability and dependency rules"
type: "nonfunctional"
category: "quality"
focus_track: "quality"
priority: "P2"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["src/document_intelligence_ai/main.py", "pyproject.toml", "enterprise-ai-architecture-docs/docs/technology-constitution.md"]
test_files: []
verification_method: "code-review"
---

# NFR-008 Maintainability and dependency rules

**Focus track:** quality (ISO/IEC 25010 maintainability)
**Current status:** PARTIAL

## Requirement
Domain logic SHALL be independent of frameworks and providers (constitution section 4), the package version SHALL have a single source, and architectural changes SHALL go through an ADR (constitution section 11).

## Measurable criteria
| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | Small pure functions; CLI separated under a `__main__` guard | met | `file_metadata.py`, CLAUDE.md conventions |
| 2 | Version defined once (for example read via `importlib.metadata`) | not met: `"0.1.0"` hardcoded in `main.py` and `pyproject.toml` | `main.py`, `pyproject.toml` |
| 3 | `pyproject.toml` description is real, not the template placeholder | not met | `pyproject.toml` |
| 4 | Domain modules do not import FastAPI or provider SDKs | target-only (no such code yet); verifiable by import check or review | constitution section 4 |
| 5 | AI service does not mutate workflow state | target-only (constitution section 3, ADR-002/003) | n/a |
| 6 | Supported extensions set is configuration, not scattered literals | partial: hardcoded `{.pdf,.png}` | `file_metadata.py` |

## Open questions
- Enforcement mechanism for dependency rules (import-linter, review only)?
