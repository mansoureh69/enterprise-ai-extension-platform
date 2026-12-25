---
name: design-review
description: Review a technical design (task spec, component specs, dependency interfaces, traceability) for completeness, consistency with approved ADRs, testability and implementability before GATE 3. Also used to validate an implementation against the approved design.
argument-hint: "<task-id> [--against-implementation]"
---

# Design review

## Purpose
Make sure a design is complete and consistent enough that a developer can implement it without inventing architecture, and that QA can test it. In `--against-implementation` mode, compare code with the approved design.

## Required inputs
- GATE 2 `valid`.
- Task spec `docs/engineering/specs/<task-id>.md`, relevant `docs/design/component-specs/CS-*`, `dependency-interfaces/DI-*`, `design-traceability.md`.
- Approved ADRs and requirements.

## Execution steps
1. Completeness: every in-scope FR/NFR acceptance criterion maps to a spec item; every spec item maps back.
2. Interfaces: function/endpoint signatures, types, Pydantic models, error codes and HTTP statuses, config keys, file locations are explicit.
3. Consistency: matches approved ADRs (no silent new decisions); naming matches existing modules.
4. Failure behaviour: every error path defined (what is raised/returned, what is logged, cleanup).
5. Security: trust boundaries, validation points, logging restrictions are specified (ask `security-engineer` when the change touches input handling, auth or logging).
6. Testability: each item has a test approach (unit/integration/contract) and measurable acceptance criteria.
7. Implementability: dependencies available (pyproject/uv.lock); no FUTURE items smuggled in.
8. Against-implementation mode: for each spec item, cite the implementing `path:line` or mark missing/divergent.

## Expected outputs
Design review report in `docs/engineering/reports/<task-id>/design-review.md` (written by the orchestrator): checklist table (item, pass/fail, evidence), findings `DR-nnn` with severity, verdict `ready for GATE 3` or `not ready`.

## Acceptance criteria
- Zero blocker findings, or blockers explicitly accepted by the human.
- Traceability is bidirectional and complete for the task scope.

## Failure conditions
- GATE 2 not valid or stale.
- The spec requires a decision not covered by an approved ADR: return to architecture-design.
- Reviewer is the same agent instance that wrote the spec: the orchestrator must run or re-check the checklist itself.
