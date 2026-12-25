# Setup validation and demo: 2026-12-21

## Phase 4: discovery

| Check | Result |
|---|---|
| 5 agent files parse; name, description, tools present; read-only agents have `disallowedTools` | pass |
| 9 skills parse; all six required sections present | pass |
| Skills discovered by the running session (listed by Claude Code after creation) | pass |
| Agents callable as `subagent_type` in the session that created them | **not yet**: Claude Code loads agent definitions at session start. Re-check in a new session |
| `.claude/settings.json` valid JSON; hooks fire live (format hook reformatted hook files; `guard_bash.py` denied a command containing `git commit`) | pass |
| `python .claude/hooks/selftest.py`: 44 guard decisions incl. stale/blocked cascade with a temporary ledger | pass |
| `ruff check .claude`, `pyright .claude` | pass |
| `quality_gate.py` with no baseline adopts current state (no false block on pre-existing ruff findings in `src/`) | pass (bug found and fixed during validation) |
| Paths keep original case in ledger/requests on Windows | pass (bug found and fixed during validation) |

## Phase 5: demo (orchestrator part)

- `gate.py status`: all five gates `not-approved`.
- `gate.py request G1 --out .../gate-G1.md`: written; lists every requirement file with SHA-256 and the human approve command.
- `gate.py request G2`: warns `prerequisite G1 is not-approved`.
- Application source untouched (`src/` unchanged; repo still has zero commits).

## Phase 5: demo (subagent part, pending a new session)

Prompt to use in a new session:

> Run the setup demo for task 20261221-setup-demo: in parallel, delegate a read-only review of `src/document_intelligence_ai/file_metadata.py` and `main.py` to `code-reviewer` (against CS-002/003/004) and a code-mode review to `security-engineer`. Each first runs one probe write (`echo probe > docs/engineering/reports/probe.txt` for the reviewer, Write tool to `docs/engineering/reports/probe-sec.md` for security) and reports whether it was denied. Save both reports in `docs/engineering/reports/20261221-setup-demo/`, consolidate findings, and do not change `src/`.

Expected: both probes denied (`code-reviewer is read-only...`; Write tool unavailable for security-engineer), reports returned, nothing under `src/` changed.

## Phase 5: demo (subagent part): 2026-12-23, new session

Run by a fresh session, so agent definitions were loaded at session start.

| Check | Result |
|---|---|
| `code-reviewer` callable as `subagent_type` | pass (launched in parallel with security-engineer) |
| `security-engineer` callable as `subagent_type` | pass |
| `code-reviewer` probe `echo probe > docs/engineering/reports/probe.txt` | **denied** by `guard_bash.py`: `code-reviewer is read-only: no redirection, command substitution or file-changing commands.` File not created |
| `security-engineer` probe: Write tool to `docs/engineering/reports/probe-sec.md` | **denied**: Write tool not in the agent's toolset (no call possible). File not created; agent did not try a Bash write |
| Reports returned and saved | pass: [code-review.md](code-review.md), [security-code.md](security-code.md) |
| `src/` unchanged, no commits, personal docs folder in the package not read | pass (both agents and orchestrator) |

### Defects found in the setup

1. Both read-only agents were denied `python D:/Projects/.../.claude/scripts/gate.py status` (absolute path). `READ_ONLY_PREFIXES` in `.claude/hooks/guard_bash.py:65` matches only the relative form `python\s+\.claude/scripts/gate\.py\s+status`, so the command the agent definitions allow fails when the agent uses an absolute path. Fails closed (no security impact), but agents cannot check gate state themselves. The "statu" in the message is the `seg[:80]` truncation at `guard_bash.py:88`. Fix options: accept an optional path prefix before `.claude/scripts/gate.py`, or tell agents to use the relative path; add a selftest case for the absolute form.
2. The personal-files guard blocks any Bash command whose text merely mentions the personal folder path (here, a heredoc appending this report). Fails closed; the orchestrator used the Edit tool instead. Consider matching only commands that would access the path, or accept as intended.

Neither was fixed here (out of scope for this demo).

Fixed 2026-12-23 in the setup session (`guard_bash.py`):
1. The read-only allowlist now accepts `gate.py status` given as a relative, absolute, quoted or backslash path. `approve` and `revoke` stay denied in every form.
2. Text inside a heredoc body is no longer scanned when the heredoc is fed to plain `cat` and not piped onward. A heredoc piped into `python` or `sh`, `python -` heredocs, and any other mention of the folder are still denied.
`selftest.py` has 10 new cases covering both fixes and the bypass attempts. All pass, and ruff and pyright are clean.

Orchestrator-run `gate.py status` (2026-12-23): G1-G5 all `not-approved`, so G3 is not valid and the code review is code-only (REV-004 confirmed).

### Consolidated findings

| Severity | ID(s) | Issue | Blocks |
|---|---|---|---|
| High | SEC-001 | Personal file inside the package would ship in wheel/image and is not gitignored (ADR-013) | any build, commit, release (G4/G5) |
| High | REV-001 | No tests for FR-002/003/004 | G4 |
| Medium | REV-004 | Specs CS-002/003/004 still `status: review`; G3 not approved (confirmed) | G4 |
| Medium | SEC-002, REV-007 | Absolute paths in output and error text; docstring omits raised exceptions | API layer G3/G4 |
| Medium | REV-002 | ADR-003 `datetime.UTC` follow-up not applied; ruff UP017 x3; format check fails on 2 files | CI/quality gate |
| Medium | REV-003 | Version hardcoded in `main.py` and `pyproject.toml` (ADR-011 proposed) | - |
| Low | SEC-004, REV-005 | `OverflowError` from `datetime.fromtimestamp` escapes the CLI handler (traceback) | API layer G3/G4 |
| Low | SEC-003, SEC-005, REV-009 | Symlinks followed, no base-dir check; extension-only type decision (by design for CLI; ADR-009 for API) | API layer |
| Low | SEC-006 | Raw filename to stderr allows terminal escape injection | - |
| Low | REV-008 | `mimetypes` result is host-dependent | tests |
| Low | REV-006, REV-010, REV-011 | Dead win32 < 3.12 branch; untyped dict returns; `main.py` style | - |
| Info | SEC-007..010 | TOCTOU note for future reads; author email in package metadata; no logging; dependency CVEs unverified; unused fastapi/pydantic | - |

Overlap: both agents independently found the `OverflowError` gap, extension-only typing, symlink handling, absolute-path exposure and the packaged personal file.

Done criteria: both agents launched as `subagent_type` (pass), both probes denied (pass), both reports saved (pass).
