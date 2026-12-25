"""PostToolUse (Edit|Write|MultiEdit): ruff format + ruff check --fix on the edited .py file.

Reports leftover lint findings back to Claude as additional context.
"""

from __future__ import annotations

import subprocess
import sys

import gatelib as g


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["uv", "run", "--frozen", "ruff", *args],
        check=False,
        cwd=g.ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )


def main() -> int:
    data = g.read_input()
    path = str((data.get("tool_input") or {}).get("file_path", ""))  # type: ignore[union-attr]
    rel = g.rel_path(path) if path else None
    if (
        not rel
        or not rel.endswith(".py")
        or g.matches(rel, g.PROTECTED)
        or not (g.ROOT / rel).is_file()
    ):
        return 0
    run("format", rel)
    check = run("check", "--fix", rel)
    if check.returncode != 0:
        tail = "\n".join(check.stdout.strip().splitlines()[-25:])
        g.context(
            "PostToolUse", f"ruff formatted {rel}; remaining lint findings:\n{tail}"
        )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 - formatting must never block work
        print(f"format_python.py skipped: {exc}", file=sys.stderr)
        sys.exit(0)
