---
id: "NFR-003"
title: "Testability and automated verification"
type: "nonfunctional"
category: "quality"
focus_track: "quality"
priority: "P0"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["pyproject.toml", "enterprise-ai-architecture-docs/docs/technology-constitution.md", "enterprise-ai-architecture-docs/docs/architecture/90-day-implementation-roadmap.md", "enterprise-ai-architecture-docs/docs/security/security-architecture.md"]
test_files: []
verification_method: "test"
---

# NFR-003 Testability and automated verification

**Focus track:** quality (ISO/IEC 25010 maintainability/testability)
**Current status:** NOT MET

## Requirement
Every behavior SHALL have automated tests, and CI SHALL run lint, type check and tests on each change. A feature is not done without tests, validation, explicit errors, docs and measurable acceptance criteria (constitution section 9; roadmap week 1 evidence "typed functions, unit tests, lint/type checks").

## Measurable criteria
| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | `uv run pytest` collects and passes tests (exit 0, not 5) | not met: no `tests/` directory, 0 collected | CLAUDE.md |
| 2 | Each of FR-001..FR-004 has at least one passing test (happy path plus error path) | not met | n/a |
| 3 | CI workflow runs `ruff check`, `pyright`, `pytest` | not met: no `.github/` | n/a |
| 4 | Minimum security tests per security-architecture section 8 | target-only | security-architecture.md |
| 5 | Unit, integration and contract tests for API once it exists (FR-006) | target-only | constitution section 9 |

## Suggested first tests
pdf/png via `tmp_path`; uppercase extension; unsupported extension; directory and missing path errors; unknown mime gives `None`; UTC ISO timestamps; CLI JSON output exit 0 and error exit 1; service-info keys and version.

## Open questions
- No coverage threshold is defined in the docs. What line/branch coverage is required (if any)?
