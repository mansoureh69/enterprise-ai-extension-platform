---
name: test-and-qa
description: Design the test strategy and write unit, integration and API contract tests for a task (pytest, FastAPI TestClient/httpx), covering edge cases, failure paths and file upload behaviour; measure coverage when tooling exists; produce reproducible defect reports. Test code only.
argument-hint: "<task-id>"
---

# Test and QA

## Purpose
Prove the implementation meets the approved acceptance criteria and expose defects with reproducible reports.

## Required inputs
- Task spec and acceptance criteria (FR/US AC-N, CS-*).
- NFR-003, ADR-014 test strategy.
- Change set from the developer.

## Execution steps
1. Build an AC -> test matrix before writing tests.
2. Choose levels: unit (pure functions), integration (CLI, filesystem with `tmp_path`, FastAPI app via `TestClient`), contract (status, `application/problem+json`, headers, OpenAPI snapshot when designed).
3. Edge and failure cases: empty, boundary sizes, oversized, wrong extension, MIME/magic-byte mismatch, malformed files, missing files, directories, permission errors, cleanup failures, concurrent requests, leak checks (no filename/body/secret in responses or logs).
4. Write tests in `tests/` mirroring the package layout; name or docstring cites the AC id.
5. Run `uv run pytest -q`; run twice if any test touches time, concurrency or filesystem to catch flakes.
6. Coverage: if `pytest-cov` is installed run `uv run pytest --cov=document_intelligence_ai --cov-report=term-missing`; otherwise report "coverage not measured" (do not install it).
7. For each product failure write a `DEF-nnn` defect report.

## Expected outputs
Tests under `tests/`, QA report (`docs/engineering/reports/<task-id>/qa.md`, written by the orchestrator): strategy, AC -> test matrix, results, coverage, defects, residual risk.

## Acceptance criteria
- Every in-scope AC has at least one test that would fail if the behaviour broke.
- Failure paths and security-relevant cases from the spec are covered.
- Defect reports are reproducible from the steps alone.
- No production code modified.

## Failure conditions
- Acceptance criteria not testable: report to the orchestrator (requirements/design issue).
- Defect requires a production fix: report `DEF-nnn`; do not touch `src/`.
- Tests flaky across two runs: report as a defect in the test or the code.
