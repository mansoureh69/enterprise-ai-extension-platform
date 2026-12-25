---
name: release-review
description: Prepare and review a release for GATE 5 - verify gates 1 to 4 are valid, version, changelog, build and package contents, deployment readiness and open risks - and write the release checklist. Never commits, tags, pushes or publishes.
argument-hint: "<version>"
---

# Release review

## Purpose
Give the human everything needed to approve a release, and nothing that performs the release.

## Required inputs
- `gate.py status` showing G1 to G4 `valid`.
- `pyproject.toml` version, README, task reports, ADR-011 (version source), ADR-013 (personal files), ADR-014/015 (CI, container).

## Execution steps
1. Confirm G1..G4 valid; list any stale gate as a blocker.
2. Version: single source (`pyproject.toml`; `importlib.metadata` per ADR-011 once implemented); version bump proposal and changelog summary from task reports.
3. Build (asks the human): `uv build`. List wheel and sdist contents by name only: `python -m zipfile -l dist/<wheel>.whl` and `tar -tzf dist/<sdist>.tar.gz`. Blocker if anything under `document_intelligence_ai/docs/` or any personal or secret file is included. Never open those files.
4. Quality: full `uv run pytest -q`, `uv run ruff check`, `uv run pyright` results.
5. Deployment readiness: config via environment, health endpoints, container/CI status per ADR-014/015 (mark FUTURE items).
6. Open findings: unresolved SEC/REV/DEF items and human risk acceptances.
7. Orchestrator writes `docs/engineering/release/<version>.md` (the checklist) and runs `gate.py request G5 --out docs/engineering/reports/<task-id>/gate-G5.md`. STOP.
8. Human performs commit, tag, push and publish after approving G5.

## Expected outputs
`docs/engineering/release/<version>.md`: version, changes, gate status, check results, package contents summary, deployment notes, open risks, rollback note. G5 request.

## Acceptance criteria
- G1..G4 valid at the time of the request.
- Package contains no personal or secret files.
- All checks pass; open risks explicitly listed for the human.

## Failure conditions
- Any earlier gate not valid.
- Build fails or package contents unsafe.
- Any attempt would require commit/tag/push/publish by an agent (hook-blocked by design).
