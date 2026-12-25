---
name: engineering-workflow
description: Orchestrate the AI engineering team through the full lifecycle (requirements, architecture/ADRs, threat model, technical design, implementation, testing, code review, release prep) with five mandatory human approval gates. Use when the user asks to build, change or ship a feature in this repository, or asks "run the engineering workflow".
argument-hint: "<task description or spec path>"
---

# Engineering workflow (orchestrator playbook)

## Purpose
Drive one task end to end through the team in `.claude/agents/`, delegating to the right specialist, running independent analyses in parallel, consolidating results, and stopping at each human gate. The main session is the orchestrator; there is exactly one level of subagents.

## Required inputs
- Task description from the human (or an existing spec path).
- `python .claude/scripts/gate.py status` output.
- `docs/engineering/approval-gates.md`, `docs/engineering/agent-team.md`.

## Execution steps
0. Create `docs/engineering/reports/<task-id>/` (task-id: `YYYYMMDD-short-slug`). Keep `progress.md` there: phase, gate states, open issues, decisions.
1. Gate check: run `gate.py status`. Start at the first gate that is not `valid`. A `stale` gate means approved artifacts changed: re-request it before going further.
2. Requirements (GATE 1): run skill `requirements-analysis` (delegate analysis to `software-architect`). Orchestrator writes/updates FR/NFR/US. Run `gate.py request G1 --out docs/engineering/reports/<task-id>/gate-G1.md`. STOP and ask the human to approve.
3. Architecture (GATE 2): in parallel, `software-architect` with `architecture-design` and `security-engineer` with `eng-security-review` (threat-model mode). Consolidate; record disagreements (see below). Request G2. STOP.
4. Technical design (GATE 3): `software-architect` writes the task spec `docs/engineering/specs/<task-id>.md` and CS updates; then `design-review` (architect self-check is not enough: the orchestrator runs the checklist and, for security-relevant designs, asks `security-engineer`). Request G3. STOP.
5. Implementation: `python-developer` with `implementation`. If it reports DEVIATIONS that change design, return to step 3 or 4 and re-request the affected gate.
6. Verification, in parallel: `qa-engineer` (`test-and-qa`), `code-reviewer` (`eng-code-review`), `security-engineer` (`eng-security-review`, code mode). Route blockers to `python-developer` (code) or `qa-engineer` (tests). Repeat until no blockers or the human accepts the risk.
7. GATE 4: save the three reports in the task folder; run `gate.py request G4 --evidence <report paths> --out .../gate-G4.md`. STOP.
8. Release (GATE 5): run `release-review`. Request G5. STOP. Commits, tags, pushes and publishing are done by the human.

## Delegation rules
- Give each subagent a self-contained prompt: task id, artifact paths, gate state, exact deliverable, and the output format from its agent file.
- Parallelise only independent analyses (steps 3 and 6). Never run two writers on the same files.
- Subagents return text; the orchestrator writes reports into `docs/engineering/reports/<task-id>/` verbatim plus a consolidation section.

## Resolving disagreements
Record in `progress.md` under "Disagreements": the question, each agent's position with evidence, the orchestrator's recommendation, and the decision owner. Technical facts are settled by evidence (run the test, read the doc). Design trade-offs and risk acceptance go to the human at the next gate. Never silently pick a side.

## Expected outputs
Task folder with `progress.md`, gate request files, agent reports; updated requirement/design/spec docs; code and tests; gate ledger entries made by the human.

## Acceptance criteria
- Every gate reached was requested with a hash list and approved by the human via `gate.py approve` (visible in `gate.py status`).
- No artifact covered by a valid gate was changed without re-approval.
- All blocker findings resolved or explicitly risk-accepted by the human in writing.
- Quality gate (pytest, ruff, pyright) passes.

## Failure conditions (stop and report to the human)
- A gate is `stale` or `blocked` and work depends on it.
- A subagent is denied by a hook for something the task genuinely needs.
- Conflicting requirements or ADRs that the team cannot resolve with evidence.
- The human has not approved the current gate. Never treat silence, "looks good" from an agent, or your own judgment as approval.
