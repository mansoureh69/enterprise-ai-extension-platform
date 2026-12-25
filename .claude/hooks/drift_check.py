"""Detect changes to approved artifacts.

SessionStart: report every gate's state, and snapshot source hashes as the
             baseline for quality_gate.py.
PostToolUse (Edit|Write|MultiEdit): if the edited file belongs to a gate that
             is approved but now stale, tell Claude the approval is invalid.
"""

from __future__ import annotations

import json
import sys

import gatelib as g

SOURCE_PATTERNS = ["src/**/*.py", "tests/**/*.py", "pyproject.toml", "uv.lock"]


def snapshot() -> dict[str, str]:
    return {f: g.file_hash(f) for f in g.iter_files(SOURCE_PATTERNS)}


def session_start() -> None:
    g.STATE_DIR.mkdir(parents=True, exist_ok=True)
    (g.STATE_DIR / "baseline.json").write_text(
        json.dumps(snapshot(), indent=1), encoding="utf-8"
    )
    status = g.gate_status()
    lines = [
        f"{gate} ({g.GATES[gate]['name']}): {s['state']}" for gate, s in status.items()
    ]
    stale = [gate for gate, s in status.items() if s["state"] == "stale"]
    text = "Engineering gate status from .claude/scripts/gate.py:\n" + "\n".join(lines)
    if stale:
        text += (
            f"\nStale approvals: {', '.join(stale)}. Approved artifacts changed since approval; "
            "the human must re-approve before work that depends on them continues."
        )
    g.context("SessionStart", text)


def post_edit(data: dict[str, object]) -> None:
    path = str((data.get("tool_input") or {}).get("file_path", ""))  # type: ignore[union-attr]
    rel = g.rel_path(path) if path else None
    if not rel:
        return
    gates = g.gates_for(rel)
    if not gates:
        return
    status = g.gate_status()
    stale = [x for x in gates if status[x]["state"] == "stale"]
    if stale:
        g.context(
            "PostToolUse",
            f"APPROVAL INVALIDATED: {rel} changed after {', '.join(stale)} was approved. "
            f"Record this in the task report and request re-approval "
            f"(python .claude/scripts/gate.py request {stale[0]}).",
        )


def main() -> int:
    data = g.read_input()
    if data.get("hook_event_name") == "SessionStart":
        session_start()
    else:
        post_edit(data)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"drift_check.py error: {exc}", file=sys.stderr)
        sys.exit(0)
