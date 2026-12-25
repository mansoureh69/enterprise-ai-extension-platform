# Engineering process (AI engineering team)

- [approval-gates.md](approval-gates.md): the five human gates, ledger, invalidation, enforcement.
- [agent-team.md](agent-team.md): roles, permission matrix, hooks, delegation and disagreement protocols.
- [sample-workflow.md](sample-workflow.md): one task end to end.
- [validation-checklist.md](validation-checklist.md): checks to run after changing the team setup.

Layout:
- `gates/ledger.json`: approvals (written only by `python .claude/scripts/gate.py approve|revoke`, run by the human).
- `specs/<task-id>.md`: per-task technical specs (GATE 3).
- `reports/<task-id>/`: progress, gate requests, agent reports.
- `release/<version>.md`: release checklists (GATE 5).

Configuration lives in `.claude/` (`settings.json`, `agents/`, `skills/`, `hooks/`, `scripts/gate.py`).
