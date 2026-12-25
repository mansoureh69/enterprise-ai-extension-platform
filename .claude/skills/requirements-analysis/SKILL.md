---
name: requirements-analysis
description: Analyse and write requirements (FR/NFR/US with acceptance criteria) for a task in this repository, check them against existing requirements and enterprise ADRs, and prepare GATE 1. Use at the start of any new feature or change.
argument-hint: "<task description>"
---

# Requirements analysis

## Purpose
Turn a task request into testable, traceable requirements in the existing `docs/requirements/` format, ready for GATE 1.

## Required inputs
- Task description from the human.
- `docs/requirements/README.md`, `traceability-matrix.md`, existing FR-*, NFR-*, US-*.
- `enterprise-ai-architecture-docs/docs/architecture/90-day-implementation-roadmap.md` and relevant ENT-ADRs.

## Execution steps
1. Restate the task in one paragraph; list explicit and implied needs.
2. Find existing FR/NFR/US that already cover parts of it; prefer extending them to duplicating.
3. Identify conflicts with ENT-ADRs, existing requirements or CLAUDE.md constraints.
4. Draft new or changed items using the existing frontmatter and numbering (next free id, never renumber). FRs use SHALL/SHOULD/MAY; user stories use "As a ..., I want ..., so that ..."; acceptance criteria `AC-N` in Given/When/Then.
5. Make each criterion measurable (status code, field, limit, error code, time).
6. Update `traceability-matrix.md` rows (test column `planned`).
7. List open questions for the human. Do not invent answers to business questions.
8. Orchestrator runs `gate.py request G1 --out docs/engineering/reports/<task-id>/gate-G1.md` and stops.

The architect returns drafts as text; the orchestrator writes `docs/requirements/**` (the architect cannot write there). Never edit `sdlc-metadata.yml`.

## Expected outputs
New/updated FR/NFR/US files, updated traceability matrix, analysis notes and open questions in the task folder, G1 request.

## Acceptance criteria
- Every requirement has at least one measurable acceptance criterion.
- Every new FR links to a user story and vice versa.
- No unresolved conflict with an accepted ADR or ENT-ADR (or it is listed as an open question).
- Scope excludes anything the human did not ask for; exclusions are listed.

## Failure conditions
- Ambiguous business intent that changes the design: stop and ask.
- Requirement contradicts an accepted ADR: stop; this needs a superseding ADR at GATE 2.
- Requirement cannot be tested as written.
