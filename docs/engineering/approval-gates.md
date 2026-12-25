# Human approval gates

Five mandatory gates. Only the human approves a gate. No agent, and not the orchestrator, can approve one on the human's behalf.

## Gates and their artifacts

| Gate | Name | Artifacts hashed into the approval (globs from `.claude/hooks/gatelib.py`) | Prerequisite |
|---|---|---|---|
| G1 | Requirements | `docs/requirements/**/*.md` (not `sdlc-metadata.yml`) | none |
| G2 | Architecture and ADRs | `docs/design/architecture-overview.md`, `docs/design/data-flow.md`, `docs/design/design-revision-*.md`, `docs/design/adrs/*.md` | G1 valid |
| G3 | Technical design | `docs/design/component-specs/*.md`, `docs/design/dependency-interfaces/*.md`, `docs/design/design-traceability.md`, `docs/engineering/specs/**/*.md` | G2 valid |
| G4 | Implementation completion | `src/**/*.py`, `tests/**/*.py`, `pyproject.toml`, `uv.lock`, `README.md` + any `--evidence` files (review, QA, security reports) | G3 valid |
| G5 | Release | `docs/engineering/release/**/*.md` + `--evidence` files | G4 valid |

## States (`python .claude/scripts/gate.py status`)

- `valid`: approved, every hashed file unchanged (and no files added or removed), prerequisite valid.
- `stale`: approved, but at least one artifact changed since approval. The approval no longer counts.
- `blocked`: own artifacts unchanged, but an upstream gate is not valid (approval cascades).
- `not-approved`: never approved or revoked.

"Material change" is defined conservatively: any byte change after normalising CRLF to LF. Re-approving an unchanged-in-substance edit is one command.

## How an approval happens

1. The orchestrator runs `python .claude/scripts/gate.py request G<n> [--evidence <reports>] --out docs/engineering/reports/<task-id>/gate-G<n>.md`. The request lists every artifact with its SHA-256 and the exact approve command.
2. The orchestrator stops and asks you.
3. You review the artifacts listed in the request, then **in your own terminal** (not through Claude Code) run:

   ```powershell
   python .claude/scripts/gate.py approve G2 --by "Your Name" --note "optional"
   ```

   The script shows the file list and requires you to type the gate id. It refuses to run without an interactive terminal, and refuses if the prerequisite gate is not valid.
4. The ledger `docs/engineering/gates/ledger.json` stores: gate, approver, UTC time, note, evidence list, and per-file hashes. `history` keeps every approve/revoke.

To withdraw an approval: `python .claude/scripts/gate.py revoke G2 --by "Your Name"`.

## Invalidation

- Editing a file covered by a valid gate triggers a permission prompt (`guard_writes.py`) stating which gates will be invalidated.
- After the edit, `drift_check.py` reports `APPROVAL INVALIDATED` to Claude; at every session start it reports all gate states.
- Downstream gates become `blocked` automatically. Re-approve from the first invalid gate forward.

## What enforces "no agent approves"

| Layer | Mechanism |
|---|---|
| Permissions | `deny` for `Edit/Write(./docs/engineering/gates/**)` and `Bash(python .claude/scripts/gate.py approve|revoke *)` in `.claude/settings.json` |
| Hooks | `guard_writes.py` denies writes to the ledger; `guard_bash.py` denies any command containing `gate.py approve|revoke`, `engineering/gates` or `ledger.json` |
| Script | `approve`/`revoke` require a TTY and a typed confirmation; Claude Code's Bash tool has no TTY |
| ADR status | `guard_writes.py` denies any write that sets an ADR `status` to `accepted`, and any edit to an accepted ADR |
| Git | All approvals are plain files you can review in `git diff` before you commit |

Limit: these stop accidents and obvious variants. A determined process with general shell access could still forge a file. Your review of `git diff docs/engineering/gates/` before committing is the final check.

## Existing approvals before this system

`docs/requirements/sdlc-metadata.yml` records a Define sign-off on 2026-12-20. It is not hash-bound, so it does not count as G1 here. Record it with `gate.py approve G1` once you have re-read the requirements.
