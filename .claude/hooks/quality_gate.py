"""Stop / SubagentStop: run tests and static checks before work is reported done.

Runs only when source files changed since the session baseline (written by
drift_check.py at SessionStart) and since the last passing run. Lint and format
checks cover only the changed .py files, so pre-existing findings in untouched
files do not block. Pytest exit code 5 (no tests collected) is a warning.
Blocks once per stop; if Claude is already continuing because of this hook
(stop_hook_active), it lets the stop through so it cannot loop forever.
"""

from __future__ import annotations

import json
import subprocess
import sys

import gatelib as g
from drift_check import snapshot

CHECK_AGENTS = {"", "python-developer", "qa-engineer"}  # "" = main session


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        check=False,
        cwd=g.ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=600,
    )


def tail(text: str, n: int = 20) -> str:
    return "\n".join(text.strip().splitlines()[-n:])


def main() -> int:
    data = g.read_input()
    if (
        data.get("stop_hook_active")
        or str(data.get("agent_type") or "") not in CHECK_AGENTS
    ):
        return 0
    current = snapshot()
    baseline_file, passed_file = (
        g.STATE_DIR / "baseline.json",
        g.STATE_DIR / "last-pass.json",
    )
    if (
        not baseline_file.is_file()
    ):  # no SessionStart snapshot yet: adopt current state as baseline
        g.STATE_DIR.mkdir(parents=True, exist_ok=True)
        baseline_file.write_text(json.dumps(current, indent=1), encoding="utf-8")
        return 0
    baseline = json.loads(baseline_file.read_text(encoding="utf-8"))
    last_pass = (
        json.loads(passed_file.read_text(encoding="utf-8"))
        if passed_file.is_file()
        else None
    )
    if current == baseline or current == last_pass:
        return 0
    changed_py = [
        f for f, h in current.items() if f.endswith(".py") and baseline.get(f) != h
    ]

    failures: list[str] = []
    notes: list[str] = []
    pytest = run(["uv", "run", "--frozen", "pytest", "-q"])
    if pytest.returncode == 5:
        notes.append("pytest: no tests collected")
    elif pytest.returncode != 0:
        failures.append("pytest failed:\n" + tail(pytest.stdout))
    pyright = run(["uv", "run", "--frozen", "pyright"])
    if pyright.returncode != 0:
        failures.append("pyright failed:\n" + tail(pyright.stdout))
    if changed_py:
        ruff = run(["uv", "run", "--frozen", "ruff", "check", *changed_py])
        if ruff.returncode != 0:
            failures.append("ruff check failed on changed files:\n" + tail(ruff.stdout))
        fmt = run(["uv", "run", "--frozen", "ruff", "format", "--check", *changed_py])
        if fmt.returncode != 0:
            failures.append("ruff format --check failed:\n" + tail(fmt.stdout))

    if failures:
        g.emit(
            {
                "decision": "block",
                "reason": "Quality gate failed. Fix or report these before completing:\n\n"
                + "\n\n".join(failures),
            }
        )
        return 0
    g.STATE_DIR.mkdir(parents=True, exist_ok=True)
    passed_file.write_text(json.dumps(current, indent=1), encoding="utf-8")
    if notes:
        print("quality gate passed; " + "; ".join(notes), file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        g.emit(
            {
                "decision": "block",
                "reason": f"quality_gate.py crashed ({exc}); run the checks manually.",
            }
        )
        sys.exit(0)
