---
name: eng-code-review
description: Independent, read-only code review of a change set in this repository against the approved spec and ADRs - logic defects, architecture compliance, security, performance, maintainability and test quality - producing a prioritized review report before GATE 4.
argument-hint: "<task-id> [paths...]"
---

# Code review (independent)

## Purpose
Give the human an independent, prioritized assessment of the implementation. The reviewer never fixes code and never resolves its own findings.

## Required inputs
- Change set: `git status`/`git diff` (repo may have no commits: treat untracked files in scope as new) or explicit paths.
- Approved spec, CS-*, ADRs, requirements.
- Developer and QA reports (read after your own pass).

## Execution steps
1. Read the spec, then the code, before any author summary.
2. Walk each changed function: inputs, branches, error paths, resources, return values.
3. Check spec compliance item by item; check ADR compliance (layering, error format, logging, validation, version source).
4. Check security and performance per the agent checklist.
5. Check tests: do they assert behaviour, cover failure paths, trace to ACs, and fail when the code is broken?
6. Run read-only checks: `uv run pytest -q`, `uv run ruff check`, `uv run pyright`.
7. Produce the report; rank by severity then by blast radius.

## Expected outputs
Review report (`docs/engineering/reports/<task-id>/code-review.md`, written by the orchestrator): scope, findings `REV-nnn` (severity, category, path:line, problem, failure scenario, direction), deviations table, test-quality assessment, verdict.

## Acceptance criteria
- Every changed file reviewed; every finding has a location and a concrete scenario.
- Blockers clearly separated from minor items and nits.
- No file modified by the reviewer.

## Failure conditions
- Change set unclear: ask the orchestrator for the exact file list.
- Spec missing or stale (`gate.py status` shows G3 not valid): review against code only and flag it as a blocker for GATE 4.
- Fix verification: a later review round re-checks findings; the original finding is closed only by the orchestrator with evidence, never by the reviewer marking its own work.
