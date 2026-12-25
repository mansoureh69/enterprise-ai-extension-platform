---
id: "US-009"
title: "Enforce the quality gate for tests, lint and types"
type: "user-story"
priority: "P0"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Developer/integrator using the CLI or library"
implements_fr: ["FR-001", "FR-002", "FR-003", "FR-004"]
implements_nfr: ["NFR-001", "NFR-002", "NFR-003"]
test_files: []
epic: "quality"
implementation_status: "partial"
---

# US-009: Enforce the quality gate for tests, lint and types

## Story
As a **developer/integrator**, I want **automated tests, a clean lint and type check, and CI that runs them**, so that **every change to the implemented behavior is verified before merge**.

## Acceptance Criteria
- [ ] AC-1: Given the repo, when I run `uv run pytest`, then tests for FR-001 to FR-004 run and pass (today: 0 collected, exit 5).
- [ ] AC-2: Given the repo, when I run `uv run ruff check`, then it exits 0 (today: 3 auto-fixable errors, e.g. UP017 `datetime.UTC`).
- [ ] AC-3: Given the repo, when I run `uv run pyright`, then it reports 0 errors (met today).
- [ ] AC-4: Given a pull request, when CI runs, then lint, type check and tests run and block merge on failure (today: no CI).
- [ ] AC-5: Given `pyproject.toml`, then ruff and pyright configuration is explicit (today: defaults).

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1 | tests/ (to be created) | Unit tests per US-001 to US-005 |
| AC-2 to AC-5 | (none yet) | Verified by CI commands, not pytest |
