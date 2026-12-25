# AI engineering team: roles, permissions, delegation

## Topology

```
Human (approves G1..G5, commits, releases)
  |
Engineering Orchestrator (main Claude Code session, skill: engineering-workflow)
  |-- software-architect   (.claude/agents/software-architect.md)
  |-- security-engineer    (.claude/agents/security-engineer.md)
  |-- python-developer     (.claude/agents/python-developer.md)
  |-- qa-engineer          (.claude/agents/qa-engineer.md)
  `-- code-reviewer        (.claude/agents/code-reviewer.md)
```

One level only. Subagents report to the orchestrator and never delegate further. The orchestrator writes all reports into `docs/engineering/reports/<task-id>/`; read-only agents return text.

## Permission matrix

| Role | Tools | May write | Always denied | Enforced by |
|---|---|---|---|---|
| Orchestrator (no `agent_type`) | all | design, requirements, specs, reports, `CLAUDE.md`; `src/**` with a prompt while G3 is not valid; `.claude/settings.json`, `hooks/`, `scripts/`, `agents/` with a prompt | gate ledger, enterprise docs, `sdlc-metadata.yml`, resume dir, git commit/push/tag/merge/rebase/reset --hard/clean, publish, `gate.py approve/revoke` | settings deny, `guard_writes.py`, `guard_bash.py` |
| software-architect | Read, Grep, Glob, Write, Edit (no Bash) | `docs/design/**`, `docs/engineering/specs/**`, only while G3 not valid | accepted ADRs, setting any ADR to accepted, everything else | agent `tools`, `guard_writes.py` |
| security-engineer | Read, Grep, Glob, Bash | nothing | Write/Edit (removed), non-allowlisted Bash, redirection | `disallowedTools`, `guard_bash.py`, `guard_writes.py` |
| python-developer | Read, Grep, Glob, Write, Edit, Bash | `src/**`, assigned `tests/**`; `pyproject.toml`/`uv.lock`/`README.md` with a prompt | design, requirements, specs, ADRs, `.claude/**`, `CLAUDE.md` | `guard_writes.py`, `guard_bash.py` |
| qa-engineer | Read, Grep, Glob, Write, Edit, Bash | `tests/**`, `conftest.py` | `src/**` (including via shell writes), everything else | `guard_writes.py`, `guard_bash.py` |
| code-reviewer | Read, Grep, Glob, Bash | nothing | Write/Edit (removed), `ruff --fix`/`format`, non-allowlisted Bash | `disallowedTools`, `guard_bash.py`, `guard_writes.py` |
| Other subagents (built-in or plugin) | per their definition | as orchestrator, except `.claude/**` and `CLAUDE.md` denied | same as orchestrator | `guard_writes.py`, `guard_bash.py` |

Read-only Bash allowlist (security-engineer, code-reviewer): `git status|diff|log|show|blame|ls-files|rev-parse`, `uv run pytest`, `uv run ruff check` (no `--fix`), `uv run ruff format --check`, `uv run pyright`, `uv tree`, `uv pip list`, `ls`, `cat`, `head`, `tail`, `wc`, `grep`, `rg`, `echo`, `pwd`, `cd`, `find` (no `-exec`/`-delete`/`-ok`), `python .claude/scripts/gate.py status`.

Everyone: `Read` of `src/document_intelligence_ai/docs/**` (personal files) is denied in settings.

## Hooks

| Event | Script | Effect |
|---|---|---|
| SessionStart | `drift_check.py` | Reports gate states; snapshots source hashes as the quality-gate baseline |
| PreToolUse Edit/Write/MultiEdit/NotebookEdit | `guard_writes.py` | Role path rules, protected paths, accepted-ADR immutability, prompt on edits to approved artifacts and on `src/**` before G3; fails closed (asks) on error |
| PreToolUse Bash/PowerShell | `guard_bash.py` | Blocks git history changes, publishing, gate approval, ledger access, resume dir, `rm -rf`; read-only allowlist; QA cannot write `src/` |
| PostToolUse Edit/Write/MultiEdit | `format_python.py` | `ruff format` + `ruff check --fix` on the edited `.py` file; reports leftovers |
| PostToolUse Edit/Write/MultiEdit | `drift_check.py` | Reports `APPROVAL INVALIDATED` when an approved artifact changes |
| Stop, SubagentStop | `quality_gate.py` | If `src`/`tests`/`pyproject`/`uv.lock` changed since session start and since the last pass: pytest, pyright, ruff check + format check on changed files; blocks completion once on failure |

## Delegation protocol

Each delegation prompt contains: task id; phase and gate state; artifact paths to read; the exact deliverable; "return in the output format of your agent file"; constraints (files in scope).

| Phase | Agents | Parallel? |
|---|---|---|
| Requirements | software-architect (analysis) | single |
| Architecture + threat model | software-architect, security-engineer | yes |
| Technical design | software-architect, then design-review by orchestrator (+ security-engineer if input/auth/logging touched) | sequential |
| Implementation | python-developer | single writer |
| Verification | qa-engineer, code-reviewer, security-engineer | yes (QA writes only `tests/**`, others read-only) |
| Fix loop | python-developer (code), qa-engineer (tests) | sequential |
| Release | orchestrator with release-review | single |

## Disagreement protocol

1. Orchestrator records the disagreement in `reports/<task-id>/progress.md`: question, positions with evidence, recommendation.
2. Factual disputes are settled by evidence (run the test, cite the doc, reproduce).
3. Design trade-offs and risk acceptance go to the human at the next gate, with both positions.
4. A finding is closed only by the orchestrator with evidence of the fix, never by the agent that raised or caused it.

## Deviation protocol

The developer lists DEVIATIONS (spec item, what changed, why). The orchestrator classifies each: implementation detail (accept, note in G4 request), spec change (architect updates spec; G3 re-approval), architecture change (new or superseding ADR; G2 re-approval).
