"""PreToolUse guard for Bash (and PowerShell).

Blocks commits/pushes/releases, destructive commands, gate approval and ledger
access for every caller, and enforces a read-only allowlist for read-only agents.
Regex based: it stops accidents and obvious variants, not a determined adversary.
"""

from __future__ import annotations

import re
import sys

import gatelib as g

READ_ONLY = {"security-engineer", "code-reviewer"}

ALWAYS_DENY: list[tuple[str, str]] = [
    (
        (
            r"\bgit\b[^|;&]*\s(commit|push|tag|merge|rebase|cherry-pick|revert|am|reset\s+--hard|clean|"
            r"filter-branch|filter-repo|update-ref|branch\s+-[dD])\b"
        ),
        "Git history changes (commit/push/tag/merge/rebase/reset --hard/clean) are human-only.",
    ),
    (r"--no-verify\b", "Skipping git hooks is not allowed."),
    (
        r"\bgh\s+(pr\s+(create|merge)|release)\b",
        "Creating PRs or releases is human-only.",
    ),
    (
        r"\b(uv\s+publish|twine\s+upload)\b",
        "Publishing packages is human-only (GATE 5).",
    ),
    (
        r"gate\.py\W+(approve|revoke)\b",
        "Gate approval/revocation is human-only. Run it in your own terminal.",
    ),
    (
        r"engineering[/\\]+gates|ledger\.json",
        "The approval ledger may only be changed by gate.py run by the human.",
    ),
    (
        r"document_intelligence_ai[/\\]+docs",
        "The personal files directory must never be read, moved or deleted.",
    ),
    (
        r"\brm\s+(-\w*r\w*f|-\w*f\w*r|--recursive\s+--force|--force\s+--recursive)\b|Remove-Item[^|;]*-Recurse",
        "Recursive forced deletion is not allowed. Ask the human.",
    ),
    (
        r"enterprise-ai-architecture-docs[^|;&]*(>|\bsed\s+-i|\bmv\b|\brm\b|\btee\b)",
        "Enterprise architecture docs are read-only.",
    ),
]

READ_ONLY_PREFIXES = [
    r"git\s+(status|diff|log|show|blame|ls-files|rev-parse)\b",
    r"uv\s+run\s+(--frozen\s+)?pytest\b",
    r"uv\s+run\s+(--frozen\s+)?ruff\s+check\b(?!.*--fix)",
    r"uv\s+run\s+(--frozen\s+)?ruff\s+format\s+--check\b",
    r"uv\s+run\s+(--frozen\s+)?pyright\b",
    r"uv\s+(tree|pip\s+list|lock\s+--check)\b",
    r"(ls|cat|head|tail|wc|grep|rg|echo|pwd|cd)\b",
    r"find\b(?!.*-(delete|exec|ok))",
    r"python\s+[\"']?([^\s\"']*[/\\])?\.claude[/\\]+scripts[/\\]+gate\.py[\"']?\s+status\b",
]
# Body of a heredoc fed to plain `cat` (not piped onward) is inert text (e.g. appending a report that names a path).
CAT_HEREDOC = re.compile(
    r"(\bcat\b[^\n|]*<<-?\s*[\"']?(\w+)[\"']?[^\n|]*\n).*?(^\s*\2\s*$)",
    re.DOTALL | re.MULTILINE,
)
WRITE_TOKENS = re.compile(
    r">|\btee\b|`|\$\(|\bsed\s+-i|\bperl\s+-i|\bmv\b|\bcp\b|\brm\b|\btouch\b|\bmkdir\b"
)


def decide(agent: str, cmd: str) -> tuple[str, str] | None:
    scanned = CAT_HEREDOC.sub(r"\1\3", cmd)
    for pattern, reason in ALWAYS_DENY:
        if re.search(pattern, scanned, re.IGNORECASE):
            return "deny", reason
    if agent in READ_ONLY:
        cleaned = re.sub(r"\d?>&\d|2>\s*/dev/null", "", cmd)
        if WRITE_TOKENS.search(cleaned):
            return (
                "deny",
                f"{agent} is read-only: no redirection, command substitution or file-changing commands.",
            )
        for seg in re.split(r"&&|\|\||;|\|", cleaned):
            seg = seg.strip()
            if seg and not any(re.match(p, seg) for p in READ_ONLY_PREFIXES):
                return (
                    "deny",
                    f"{agent} is read-only; command not on the read-only allowlist: {seg[:80]}",
                )
    if (
        agent == "qa-engineer"
        and re.search(r"\bsrc[/\\]", cmd)
        and WRITE_TOKENS.search(cmd)
    ):
        return "deny", "qa-engineer may not modify production code under src/."
    if (
        agent == "qa-engineer"
        and re.search(r"ruff\s+(format(?!\s+--check)|check\b.*--fix)", cmd)
        and not re.search(r"\btests[/\\]", cmd)
    ):
        return (
            "deny",
            "qa-engineer may only auto-format test files; pass tests/ paths explicitly.",
        )
    return None


def main() -> int:
    data = g.read_input()
    cmd = str((data.get("tool_input") or {}).get("command", ""))  # type: ignore[union-attr]
    if not cmd:
        return 0
    result = decide(str(data.get("agent_type") or ""), cmd)
    if result:
        g.pre_decision(*result)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        g.pre_decision(
            "ask",
            f"guard_bash.py failed ({type(exc).__name__}: {exc}). Review this command manually.",
        )
        sys.exit(0)
