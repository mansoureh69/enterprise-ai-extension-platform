---
id: "ADR-014"
title: "Tooling configuration, test strategy and Linux CI plan"
type: "adr"
status: "proposed"
version: "1.1"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-001", "NFR-002", "NFR-003", "NFR-004", "NFR-005"]
satisfies_fr: ["FR-001"]
evidence: "inferred"
---

# ADR-014: Tooling configuration, test strategy and Linux CI plan

(File name keeps the original slug so cross-references stay valid. NFR-004 added to `satisfies_nfr` because the required security tests are specified here.)

## Status
PROPOSED (revised 2026-12-20 per user direction). The human accepts or redirects it at the Design sign-off.

## Context
There is no ruff, pyright or pytest config, no tests and no CI; `ruff check` reports 3 auto-fixable errors and `pytest` exits 5 (CLAUDE.md). The project's own quality gate says a feature is not done without tests (NFR-002, NFR-003, US-009). Fact checked by the orchestrator on 2026-12-20: `git remote -v` shows NO remote and the repo has zero commits (branch `master`).

## Decision
We will keep pytest, Ruff and pyright and add `[tool.ruff]` (select E, F, I, UP, B), `[tool.pyright]` (standard mode) and `[tool.pytest.ini_options]` (`testpaths = ["tests"]`) to `pyproject.toml`.

Coverage: 80% line coverage via `pytest-cov` is an initial quality TARGET (PROPOSAL), explicitly NOT the only quality criterion; the required tests below are a separate, mandatory criterion.

Required explicit tests (specified now, implemented in Develop = FUTURE):
- Malicious uploads: spoofed extension, spoofed MIME, polyglot-style content, path-traversal filename, null bytes and very long filenames.
- Malformed files: truncated or corrupt PDF/PNG bytes with valid magic bytes (documenting that magic bytes are not validity proof).
- Oversized files: via `Content-Length` and via a streamed overrun without a truthful header.
- Cleanup failures: temp file removed after success and failure; a failing delete is handled, logged without filename, and does not turn success into a 500; orphan sweep (ADR-010).
- Concurrent requests: temp isolation and no cross-request leakage of content or correlation ids.
- API error responses: RFC 9457 shape, `X-Correlation-ID` on every response, no stack trace or internal detail (ADR-008).
- Log-leak test (ADR-012) and OpenAPI snapshot test (ADR-007).

CI: one GitHub Actions workflow, Linux (`ubuntu-latest`) only, running setup-uv, `uv sync --locked`, `ruff check`, `ruff format --check`, `pyright`, `pytest`, `uv build` plus a wheel-content check (ADR-013). No Windows CI unless a concrete compatibility requirement appears. Because no GitHub remote exists, the workflow file is written and kept as a PLAN in the repo; remote CI is configured ONLY AFTER a GitHub remote exists (check `git remote -v` first). Until then the same commands run locally via `uv run`.

## Alternatives considered
- pre-commit only: fast feedback, but not a merge gate.
- Strict pyright on `src` from day one: friction with FastAPI/Pydantic generics before any code exists (UNVERIFIED expectation); standard now, tighten later.
- Windows (and macOS) in the CI matrix: rejected unless a concrete compatibility requirement exists; the production image is Linux (ADR-015).
- Coverage threshold as the sole gate: rejected; it encourages low-value tests.

## Consequences
- Easier: every change is gated locally now and remotely later; the 3 ruff errors get fixed once; security-relevant behaviors have named tests.
- Accepted cost: CI minutes and maintenance once a remote exists; a coverage threshold may still encourage low-value tests; Windows-only path or permission bugs (dev host is Windows 11) will not be caught by CI, only locally.
- Linked: NFR-001, NFR-002, NFR-003, NFR-004, NFR-005, US-009.

## Open questions for the human
Answered by the user and removed: Windows in the CI matrix (no); remote check (done: no remote).
1. UNRESOLVED: when a GitHub remote will exist, and the repo owner/visibility for Actions.
2. UNRESOLVED: whether the plan-only workflow file is committed before a remote exists (proposal: yes, it is inert).
3. UNRESOLVED: 80% is a proposal; confirm the figure and whether it is enforced (`--cov-fail-under`) or advisory.
4. UNVERIFIED: GitHub Actions action versions and `setup-uv` usage have not been checked against current docs.
