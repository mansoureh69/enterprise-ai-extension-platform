"""Shared helpers for the engineering-team hooks and the gate CLI.

Stdlib only. Imported by .claude/hooks/*.py and .claude/scripts/gate.py.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(
    os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2]
).resolve()
LEDGER = ROOT / "docs" / "engineering" / "gates" / "ledger.json"
STATE_DIR = ROOT / ".claude" / "state"

# Gate order matters: a gate is valid only if the previous one is valid.
GATES: dict[str, dict[str, object]] = {
    "G1": {
        "name": "Requirements approval",
        "patterns": ["docs/requirements/**/*.md"],
    },
    "G2": {
        "name": "Architecture and ADR approval",
        "patterns": [
            "docs/design/architecture-overview.md",
            "docs/design/data-flow.md",
            "docs/design/design-revision-*.md",
            "docs/design/adrs/*.md",
        ],
    },
    "G3": {
        "name": "Technical design approval",
        "patterns": [
            "docs/design/component-specs/*.md",
            "docs/design/dependency-interfaces/*.md",
            "docs/design/design-traceability.md",
            "docs/engineering/specs/**/*.md",
        ],
    },
    "G4": {
        "name": "Implementation completion approval",
        "patterns": [
            "src/**/*.py",
            "tests/**/*.py",
            "pyproject.toml",
            "uv.lock",
            "README.md",
        ],
    },
    "G5": {
        "name": "Release approval",
        "patterns": ["docs/engineering/release/**/*.md"],
    },
}
ORDER = list(GATES)
SKIP_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "node_modules",
}

# Paths nobody but the human may write (agents and orchestrator alike).
PROTECTED = [
    "src/document_intelligence_ai/docs/**",  # personal resume: never read, move or write
    "docs/engineering/gates/**",  # approval ledger: human-only via gate.py in own terminal
    "enterprise-ai-architecture-docs/**",  # upstream source of truth
    "docs/requirements/sdlc-metadata.yml",  # managed only by the agentic-sdlc script
]


def glob_to_regex(pattern: str) -> re.Pattern[str]:
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + r"\Z", re.IGNORECASE)


def matches(rel: str, patterns: list[str]) -> bool:
    return any(glob_to_regex(p).match(rel) for p in patterns)


def rel_path(path: str | os.PathLike[str]) -> str | None:
    """Project-relative POSIX path, or None when outside the project."""
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    try:
        # relpath compares case-insensitively on Windows but keeps the path's own case
        rel = os.path.relpath(os.path.abspath(p), str(ROOT))
    except ValueError:  # different drive on Windows
        return None
    rel = rel.replace("\\", "/")
    return None if rel.startswith("../") or rel == ".." else rel


def iter_files(patterns: list[str]) -> list[str]:
    found: set[str] = set()
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            rel = rel_path(Path(dirpath) / name)
            if rel and matches(rel, patterns):
                found.add(rel)
    return sorted(found)


def file_hash(rel: str) -> str:
    # Normalise CRLF so a Windows checkout does not look like drift.
    data = (ROOT / rel).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def gate_files(gate: str, evidence: list[str] | None = None) -> dict[str, str]:
    files = iter_files(list(GATES[gate]["patterns"]))  # type: ignore[arg-type]
    files += [e for e in (evidence or []) if e not in files]
    return {f: file_hash(f) for f in files if (ROOT / f).is_file()}


def load_ledger() -> dict[str, object]:
    if LEDGER.is_file():
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    return {"version": 1, "approvals": {}, "history": []}


def gate_status(
    ledger: dict[str, object] | None = None,
) -> dict[str, dict[str, object]]:
    """Per gate: state in {valid, stale, blocked, not-approved} plus changed files."""
    ledger = ledger or load_ledger()
    approvals: dict[str, dict[str, object]] = ledger.get("approvals", {})  # type: ignore[assignment]
    result: dict[str, dict[str, object]] = {}
    prev_valid = True
    for gate in ORDER:
        entry = approvals.get(gate)
        if not entry:
            result[gate] = {"state": "not-approved", "changed": []}
            prev_valid = False
            continue
        recorded: dict[str, str] = entry["files"]  # type: ignore[assignment]
        current = gate_files(gate, list(entry.get("evidence", [])))  # type: ignore[arg-type]
        changed = sorted(
            f for f in set(recorded) | set(current) if recorded.get(f) != current.get(f)
        )
        if changed:
            state = "stale"
        elif not prev_valid:
            state = "blocked"  # own files intact, but an upstream gate is not valid
        else:
            state = "valid"
        result[gate] = {
            "state": state,
            "changed": changed,
            "approved_by": entry.get("approved_by"),
            "approved_at": entry.get("approved_at"),
        }
        prev_valid = state == "valid"
    return result


def gates_for(rel: str) -> list[str]:
    return [g for g in ORDER if matches(rel, list(GATES[g]["patterns"]))]  # type: ignore[arg-type]


def read_input() -> dict[str, object]:
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    return json.loads(raw) if raw.strip() else {}


def emit(obj: dict[str, object]) -> None:
    sys.stdout.write(json.dumps(obj))
    sys.stdout.flush()


def pre_decision(decision: str, reason: str) -> None:
    emit(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": decision,
                "permissionDecisionReason": reason,
            }
        }
    )


def context(event: str, text: str) -> None:
    emit({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}})


def now() -> str:
    return datetime.now(UTC).isoformat()
