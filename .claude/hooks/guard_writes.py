"""PreToolUse guard for Edit|Write|MultiEdit|NotebookEdit.

Deny > ask > (no output = normal permission flow). Never emits "allow".
Role is taken from the hook input's agent_type (absent = orchestrator/main session).
"""

from __future__ import annotations

import re
import sys

import gatelib as g

READ_ONLY = {"security-engineer", "code-reviewer"}
ADR_FILE = "docs/design/adrs/adr-*.md"
ACCEPT_RE = re.compile(
    r'^\s*status:\s*["\']?accepted\b|^##\s*Status\s*\n+\s*Accepted\b',
    re.IGNORECASE | re.MULTILINE,
)
SAFETY_FILES = [
    ".claude/settings.json",
    ".claude/hooks/**",
    ".claude/scripts/**",
    ".claude/agents/**",
]
TEAM_CONFIG = SAFETY_FILES + [
    ".claude/skills/**",
    "CLAUDE.md",
]  # subagents may not touch any of these


def new_text(tool_input: dict[str, object]) -> str:
    parts = [
        str(tool_input.get(k, "")) for k in ("content", "new_string", "new_source")
    ]
    for e in tool_input.get("edits", []) or []:  # MultiEdit
        if isinstance(e, dict):
            parts.append(str(e.get("new_string", "")))
    return "\n".join(parts)


def decide(
    agent: str, rel: str | None, tool_input: dict[str, object]
) -> tuple[str, str] | None:
    if rel is None:
        return (
            ("deny", "Write outside the project is not allowed for team agents.")
            if agent
            else None
        )

    if g.matches(rel, g.PROTECTED):
        return (
            "deny",
            f"{rel} is protected (resume dir, gate ledger, enterprise docs or SDLC state). Human only.",
        )

    # ADRs: accepted ones are immutable; nobody but the human may mark one accepted.
    if g.matches(rel, [ADR_FILE]):
        path = g.ROOT / rel
        if path.is_file() and ACCEPT_RE.search(
            path.read_text(encoding="utf-8", errors="replace")
        ):
            return (
                "deny",
                f"{rel} is an ACCEPTED ADR. Supersede it with a new ADR instead of editing it.",
            )
        if ACCEPT_RE.search(new_text(tool_input)):
            return (
                "deny",
                "Only the human may set an ADR status to accepted (at GATE 2).",
            )

    status = g.gate_status()

    # Role rules.
    if agent in READ_ONLY:
        return (
            "deny",
            f"{agent} is read-only. Return findings to the orchestrator instead of writing files.",
        )
    if agent == "qa-engineer":
        if not (g.matches(rel, ["tests/**", "**/conftest.py"])):
            return (
                "deny",
                "qa-engineer may modify test code only (tests/**, conftest.py). Report defects instead.",
            )
    elif agent == "software-architect":
        if not g.matches(rel, ["docs/design/**", "docs/engineering/specs/**"]):
            return (
                "deny",
                "software-architect may only write design docs (docs/design/**, docs/engineering/specs/**).",
            )
        if status["G3"]["state"] == "valid":
            return (
                "deny",
                (
                    "Design is approved (G3 valid): architect is read-only during "
                    "implementation. Raise a change request with the orchestrator."
                ),
            )
    elif agent == "python-developer":
        if g.matches(rel, ["pyproject.toml", "uv.lock", "README.md"]):
            return (
                "ask",
                f"python-developer wants to change {rel} (dependencies/packaging). Approve?",
            )
        if not g.matches(rel, ["src/**", "tests/**"]):
            return (
                "deny",
                "python-developer may only write src/** and assigned tests/**. Report deviations.",
            )
    elif agent and g.matches(rel, TEAM_CONFIG):
        return "deny", "Subagents may not change team configuration or safeguards."
    elif not agent and g.matches(rel, SAFETY_FILES):
        return (
            "ask",
            f"Orchestrator wants to change safeguard/config file {rel}. Approve?",
        )

    # Gate rules (all writers).
    approved = [x for x in g.gates_for(rel) if status[x]["state"] == "valid"]
    if approved:
        later = g.ORDER[g.ORDER.index(approved[0]) + 1 :]
        return "ask", (
            f"{rel} is covered by approved {', '.join(approved)}. This edit invalidates it "
            f"(and downstream {', '.join(later) or 'none'}). Re-approval will be required. Proceed?"
        )
    if g.matches(rel, ["src/**"]) and status["G3"]["state"] != "valid":
        return (
            "ask",
            f"GATE 3 (technical design) is {status['G3']['state']}. Edit application source anyway?",
        )
    return None


def main() -> int:
    data = g.read_input()
    tool_input = data.get("tool_input") or {}
    path = tool_input.get("file_path") or tool_input.get("notebook_path")  # type: ignore[union-attr]
    if not path:
        return 0
    result = decide(
        str(data.get("agent_type") or ""), g.rel_path(str(path)), tool_input
    )  # type: ignore[arg-type]
    if result:
        g.pre_decision(*result)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 - fail closed: a broken guard must not silently allow writes
        g.pre_decision(
            "ask",
            f"guard_writes.py failed ({type(exc).__name__}: {exc}). Review this write manually.",
        )
        sys.exit(0)
