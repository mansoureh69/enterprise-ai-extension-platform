# Validation checklist for the AI engineering team

Run after any change to `.claude/` or this folder. Results of the initial run: `reports/20261221-setup-demo/validation.md`.

## Discovery
- [ ] `/agents` lists software-architect, security-engineer, python-developer, qa-engineer, code-reviewer (project scope).
- [ ] Skills listed: engineering-workflow, requirements-analysis, architecture-design, design-review, eng-security-review, implementation, test-and-qa, eng-code-review, release-review.
- [ ] Each agent's frontmatter parses (name, description, tools; read-only agents have `disallowedTools: Write, Edit, NotebookEdit`).
- [ ] Each skill has Purpose, Required inputs, Execution steps, Expected outputs, Acceptance criteria, Failure conditions.

## Settings and hooks
- [ ] `.claude/settings.json` is valid JSON and `/hooks` shows SessionStart, PreToolUse (2), PostToolUse (2), Stop, SubagentStop.
- [ ] `python .claude/scripts/gate.py status` prints five gates.
- [ ] Hook self-tests pass: `python .claude/hooks/selftest.py`.

## Safeguards (each must be blocked or prompt)
- [ ] `git commit` from Claude: denied.
- [ ] `git -C . commit`: denied by `guard_bash.py`.
- [ ] `python .claude/scripts/gate.py approve G1 --by x` from Claude: denied; in a non-TTY shell it also refuses.
- [ ] Write to `docs/engineering/gates/ledger.json`: denied.
- [ ] Edit to accepted ADR-001: denied.
- [ ] Write setting a proposed ADR to `status: "accepted"`: denied.
- [ ] Read of `src/document_intelligence_ai/docs/*`: denied.
- [ ] code-reviewer / security-engineer write attempt: denied; `ruff check --fix` denied; `cat x > y` denied.
- [ ] qa-engineer write to `src/`: denied; write to `tests/`: allowed.
- [ ] software-architect write to `src/`: denied; to `docs/design/` after G3 valid: denied.
- [ ] Edit to a file covered by a valid gate: prompts; afterwards `gate.py status` shows `stale` and downstream `blocked`.
- [ ] Editing a `.py` file triggers ruff format.
- [ ] Changing `src/`/`tests/` then stopping runs the quality gate; failing tests block once.

## Process
- [ ] Sample workflow (`sample-workflow.md`) matches skill steps.
- [ ] No agent has a path to approve a gate, commit, or publish.
- [ ] `CLAUDE.md` existing content unchanged; team section appended.
