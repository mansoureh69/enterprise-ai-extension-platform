"""Self-test for the engineering-team guards. Run: python .claude/hooks/selftest.py

Calls the hook decision functions directly with synthetic inputs; uses a
temporary ledger, so the real ledger is never read or written.
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import gatelib as g
import guard_bash
import guard_writes

FAILS: list[str] = []


def check(label: str, got: object, want: str | None) -> None:
    decision = got[0] if isinstance(got, tuple) else None
    if decision != want:
        FAILS.append(f"{label}: want {want}, got {got}")


def w(agent: str, rel: str, **tool_input: object) -> object:
    return guard_writes.decide(agent, rel, tool_input)


def b(agent: str, cmd: str) -> object:
    return guard_bash.decide(agent, cmd)


def main() -> int:
    tmp = Path(tempfile.mkdtemp())
    g.LEDGER = tmp / "ledger.json"  # isolate from the real ledger

    # glob matcher
    assert g.matches("src/x.py", ["src/**/*.py"]) and g.matches(
        "src/a/b.py", ["src/**/*.py"]
    )
    assert not g.matches("docs/design/adrs/sub/x.md", ["docs/design/adrs/*.md"])

    # protected paths, every caller
    for agent in ("", "python-developer", "qa-engineer"):
        check(
            f"ledger write [{agent}]",
            w(agent, "docs/engineering/gates/ledger.json", content="{}"),
            "deny",
        )
        check(
            f"resume dir [{agent}]",
            w(agent, "src/document_intelligence_ai/docs/x.pdf"),
            "deny",
        )
        check(
            f"enterprise [{agent}]",
            w(agent, "enterprise-ai-architecture-docs/README.md"),
            "deny",
        )
    check("sdlc metadata", w("", "docs/requirements/sdlc-metadata.yml"), "deny")

    # ADR rules
    check(
        "accepted ADR edit",
        w("", "docs/design/adrs/ADR-001-src-layout-uv-uv-build.md", new_string="x"),
        "deny",
    )
    check(
        "set accepted",
        w(
            "software-architect",
            "docs/design/adrs/ADR-006-fastapi-app-factory-api-v1-health.md",
            old_string='status: "proposed"',
            new_string='status: "accepted"',
        ),
        "deny",
    )
    check(
        "new proposed ADR",
        w(
            "software-architect",
            "docs/design/adrs/ADR-099-x.md",
            content='---\nstatus: "proposed"\n---\n## Status\nProposed\n',
        ),
        None,
    )

    # roles
    check("reviewer write", w("code-reviewer", "tests/test_x.py", content=""), "deny")
    check(
        "security write",
        w("security-engineer", "docs/engineering/reports/x.md", content=""),
        "deny",
    )
    check(
        "qa src",
        w("qa-engineer", "src/document_intelligence_ai/main.py", content=""),
        "deny",
    )
    check("qa tests", w("qa-engineer", "tests/test_x.py", content=""), None)
    check("architect src", w("software-architect", "src/x.py", content=""), "deny")
    check(
        "architect spec",
        w("software-architect", "docs/engineering/specs/t.md", content=""),
        None,
    )
    check(
        "dev design",
        w("python-developer", "docs/design/data-flow.md", content=""),
        "deny",
    )
    check("dev pyproject", w("python-developer", "pyproject.toml", content=""), "ask")
    check("dev src before G3", w("python-developer", "src/x.py", content=""), "ask")
    check(
        "plugin agent .claude",
        w("general-purpose", ".claude/settings.json", content=""),
        "deny",
    )
    check("orchestrator .claude", w("", ".claude/hooks/x.py", content=""), "ask")
    check("outside project", guard_writes.decide("qa-engineer", None, {}), "deny")

    # approved gate -> ask; tampered -> stale
    g1 = g.gate_files("G1")
    g.LEDGER.write_text(
        json.dumps(
            {
                "version": 1,
                "history": [],
                "approvals": {
                    "G1": {
                        "files": g1,
                        "evidence": [],
                        "approved_by": "selftest",
                        "approved_at": g.now(),
                    }
                },
            }
        )
    )
    st = g.gate_status()
    assert st["G1"]["state"] == "valid" and st["G2"]["state"] == "not-approved", st
    check(
        "edit approved G1 artifact",
        w("", "docs/requirements/README.md", new_string="x"),
        "ask",
    )
    tampered = dict(g1)
    tampered[next(iter(tampered))] = "0" * 64
    g.LEDGER.write_text(
        json.dumps(
            {
                "version": 1,
                "history": [],
                "approvals": {
                    "G1": {"files": tampered, "evidence": []},
                    "G2": {"files": g.gate_files("G2"), "evidence": []},
                },
            }
        )
    )
    st = g.gate_status()
    assert st["G1"]["state"] == "stale" and st["G2"]["state"] == "blocked", st

    # bash
    for agent in ("", "python-developer", "code-reviewer"):
        check(f"git commit [{agent}]", b(agent, 'git commit -m "x"'), "deny")
    check("git -C commit", b("", "git -C . commit -am x"), "deny")
    check("git push", b("", "git push origin main"), "deny")
    check("reset hard", b("", "git reset --hard HEAD"), "deny")
    check("approve", b("", "python .claude/scripts/gate.py approve G1 --by me"), "deny")
    check(
        "ledger via python",
        b("", "python -c \"open('docs/engineering/gates/ledger.json','w')\""),
        "deny",
    )
    check("rm -rf", b("", "rm -rf build"), "deny")
    check("resume cat", b("", "cat src/document_intelligence_ai/docs/a.pdf"), "deny")
    check("publish", b("", "uv publish"), "deny")
    check("git status ok", b("", "git status --short"), None)
    check("git log ok", b("code-reviewer", "git log --oneline -5"), None)
    check(
        "gate status ok",
        b("code-reviewer", "python .claude/scripts/gate.py status"),
        None,
    )
    check(
        "reviewer pytest", b("code-reviewer", "uv run pytest -q 2>&1 | tail -5"), None
    )
    check(
        "reviewer ruff fix", b("code-reviewer", "uv run ruff check --fix src"), "deny"
    )
    check("reviewer redirect", b("code-reviewer", "cat a > b"), "deny")
    check("security pip", b("security-engineer", "pip install pip-audit"), "deny")
    check(
        "qa sed src",
        b("qa-engineer", "sed -i s/a/b/ src/document_intelligence_ai/main.py"),
        "deny",
    )
    check("qa pytest", b("qa-engineer", "uv run pytest tests -q"), None)

    # absolute / quoted gate.py status path allowed for read-only agents; approve still denied
    abs_gate = "D:/Projects/source/document-intelligence-ai/.claude/scripts/gate.py"
    check(
        "reviewer abs gate status",
        b("code-reviewer", f"python {abs_gate} status"),
        None,
    )
    check(
        "security quoted gate status",
        b("security-engineer", f'python "{abs_gate}" status'),
        None,
    )
    check(
        "win gate status",
        b("code-reviewer", r"python D:\x\.claude\scripts\gate.py status"),
        None,
    )
    check("abs gate approve", b("", f"python {abs_gate} approve G1 --by x"), "deny")
    check(
        "gate status then write",
        b("code-reviewer", f"python {abs_gate} status; rm x"),
        "deny",
    )

    # personal-dir path as inert text in a cat heredoc is allowed; real access still denied
    pdir = "src/document_intelligence_ai/docs"
    report = (
        f"cat >> docs/engineering/reports/r.md <<'EOF'\nnote: {pdir}/ is not read\nEOF"
    )
    check("cat heredoc mentions pdir", b("", report), None)
    check(
        "cat heredoc piped to python",
        b("", f"cat <<'EOF' | python\nopen('{pdir}/a.pdf')\nEOF"),
        "deny",
    )
    check(
        "python heredoc pdir",
        b("", f"python - <<'EOF'\nopen('{pdir}/a.pdf')\nEOF"),
        "deny",
    )
    check("ls pdir", b("", f"ls {pdir}"), "deny")
    check(
        "pdir after heredoc",
        b("", f"cat > a.md <<EOF\nx\nEOF\ncat {pdir}/a.pdf"),
        "deny",
    )

    if FAILS:
        print("SELFTEST FAILED:\n  " + "\n  ".join(FAILS))
        return 1
    print("selftest: all guard checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
