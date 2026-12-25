---
name: implementation
description: Implement an approved technical specification (GATE 3 valid) in src/ following project conventions (Python 3.12, uv, FastAPI/Pydantic v2 where designed, structured logging, explicit errors), with tests when assigned, and report deviations. Use for the python-developer step.
argument-hint: "<task-id>"
---

# Implementation

## Purpose
Turn the approved spec into production-quality code without changing the approved architecture.

## Required inputs
- GATE 3 `valid` (`gate.py status`).
- `docs/engineering/specs/<task-id>.md`, cited CS-*/DI-* and ADRs.
- Existing code and callers in `src/document_intelligence_ai/`.

## Execution steps
1. Read spec and touched code; list every place the change must reach (callers, exports, entry points, config, tests).
2. Implement smallest complete change per spec item; reuse existing helpers and stdlib; no speculative options.
3. Errors: typed exceptions internally; API errors per ADR-008 (RFC 9457, closed code set, correlation id) when the API exists.
4. Logging per ADR-012: structured, no filenames, document content or secrets.
5. Validation at trust boundaries per ADR-009/010 when handling files.
6. Tests when assigned: unit tests for each spec item; otherwise leave tests to QA but keep code testable.
7. Run `uv run pytest -q`, `uv run ruff check <files>`, `uv run ruff format --check <files>`, `uv run pyright`.
8. Report to the orchestrator in the agent's output format, including DEVIATIONS.

## Expected outputs
Code changes in `src/**` (and assigned tests), developer report with spec-to-code mapping, deviations and check results.

## Acceptance criteria
- Every in-scope spec item implemented or listed as a deviation with reason.
- All checks pass; no new pyright errors; changed files lint-clean.
- No edits outside `src/**`/assigned `tests/**`; no dependency changes without human approval.
- No secrets, filenames or document content in logs or error responses.

## Failure conditions
- GATE 3 not valid: stop (do not proceed by accepting each permission prompt).
- Spec ambiguous or wrong: stop on that item, report DEVIATION, return.
- Required dependency missing: report; do not install.
- Quality gate fails and cannot be fixed within the spec.
