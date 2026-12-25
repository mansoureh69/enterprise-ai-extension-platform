"""Human approval gate CLI.

  python .claude/scripts/gate.py status              anyone (agents allowed)
  python .claude/scripts/gate.py request G2 [--out F] orchestrator: print/write approval request
  python .claude/scripts/gate.py approve G2 --by NAME [--evidence F ...] [--note TEXT]   HUMAN ONLY
  python .claude/scripts/gate.py revoke G2 --by NAME [--note TEXT]                       HUMAN ONLY

approve/revoke require an interactive terminal and a typed confirmation, so they
fail inside Claude Code's Bash tool (no TTY) even if the guard hook were bypassed.
Run them in your own terminal, not via Claude.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hooks"))
import gatelib as g


def cmd_status(_: argparse.Namespace) -> int:
    status = g.gate_status()
    for gate in g.ORDER:
        s = status[gate]
        line = f"{gate} {g.GATES[gate]['name']:<38} {s['state']}"
        if s.get("approved_by"):
            line += f"  (by {s['approved_by']} at {s['approved_at']})"
        print(line)
        for f in s["changed"][:20]:  # type: ignore[index]
            print(f"     changed: {f}")
    return 0


def cmd_request(args: argparse.Namespace) -> int:
    gate = args.gate
    status = g.gate_status()
    idx = g.ORDER.index(gate)
    files = g.gate_files(gate, args.evidence)
    lines = [
        f"# Approval request: {gate} {g.GATES[gate]['name']}",
        "",
        f"Generated: {g.now()}",
        f"Current state: {status[gate]['state']}",
    ]
    if idx and status[g.ORDER[idx - 1]]["state"] != "valid":
        lines.append(
            f"WARNING: prerequisite {g.ORDER[idx - 1]} is {status[g.ORDER[idx - 1]]['state']}; "
            "approve it first."
        )
    lines += [
        "",
        "## Artifacts and SHA-256 (CRLF-normalised)",
        "",
        "| File | SHA-256 |",
        "|---|---|",
    ]
    lines += [f"| `{f}` | `{h[:16]}…` |" for f, h in files.items()]
    ev = " ".join(f"--evidence {e}" for e in args.evidence)
    lines += [
        "",
        "## To approve (human, in your own terminal)",
        "",
        "```",
        f'python .claude/scripts/gate.py approve {gate} --by "<your name>" {ev}'.rstrip(),
        "```",
    ]
    text = "\n".join(lines) + "\n"
    if args.out:
        out = g.ROOT / args.out
        rel = g.rel_path(out)
        if rel is None or not rel.startswith("docs/engineering/reports/"):
            print("--out must be under docs/engineering/reports/", file=sys.stderr)
            return 2
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"wrote {rel}")
    else:
        print(text)
    return 0


def _confirm(gate: str, verb: str) -> bool:
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print(
            f"{verb} needs an interactive terminal. Run it yourself, outside Claude Code.",
            file=sys.stderr,
        )
        return False
    typed = input(f"Type the gate id ({gate}) to {verb} it: ").strip()
    return typed == gate


def _write(ledger: dict[str, object]) -> None:
    g.LEDGER.parent.mkdir(parents=True, exist_ok=True)
    g.LEDGER.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")


def cmd_approve(args: argparse.Namespace) -> int:
    gate = args.gate
    status = g.gate_status()
    idx = g.ORDER.index(gate)
    if idx and status[g.ORDER[idx - 1]]["state"] != "valid":
        print(
            f"Refused: prerequisite {g.ORDER[idx - 1]} is {status[g.ORDER[idx - 1]]['state']}.",
            file=sys.stderr,
        )
        return 1
    for e in args.evidence:
        if not (g.ROOT / e).is_file():
            print(f"Refused: evidence file not found: {e}", file=sys.stderr)
            return 1
    files = g.gate_files(gate, args.evidence)
    if not files:
        print(f"Refused: {gate} has no artifacts to approve.", file=sys.stderr)
        return 1
    print(f"{gate} {g.GATES[gate]['name']}: {len(files)} files")
    for f in files:
        print(f"  {f}")
    if not _confirm(gate, "approve"):
        return 1
    ledger = g.load_ledger()
    entry = {
        "gate": gate,
        "approved_by": args.by,
        "approved_at": g.now(),
        "note": args.note,
        "evidence": args.evidence,
        "files": files,
    }
    ledger["approvals"][gate] = entry  # type: ignore[index]
    ledger["history"].append(
        {
            "action": "approve",
            **{k: v for k, v in entry.items() if k != "files"},  # type: ignore[union-attr]
            "file_count": len(files),
        }
    )
    _write(ledger)
    print(f"{gate} approved.")
    return 0


def cmd_revoke(args: argparse.Namespace) -> int:
    ledger = g.load_ledger()
    if args.gate not in ledger["approvals"]:  # type: ignore[operator]
        print(f"{args.gate} is not approved.", file=sys.stderr)
        return 1
    if not _confirm(args.gate, "revoke"):
        return 1
    del ledger["approvals"][args.gate]  # type: ignore[attr-defined]
    ledger["history"].append(
        {
            "action": "revoke",
            "gate": args.gate,
            "by": args.by,  # type: ignore[union-attr]
            "at": g.now(),
            "note": args.note,
        }
    )
    _write(ledger)
    print(f"{args.gate} revoked.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    for name, fn in (
        ("request", cmd_request),
        ("approve", cmd_approve),
        ("revoke", cmd_revoke),
    ):
        sp = sub.add_parser(name)
        sp.add_argument("gate", choices=g.ORDER)
        sp.add_argument(
            "--evidence",
            nargs="*",
            default=[],
            help="extra files hashed into the approval",
        )
        if name == "request":
            sp.add_argument(
                "--out", help="write request under docs/engineering/reports/"
            )
        else:
            sp.add_argument("--by", required=True)
            sp.add_argument("--note", default="")
        sp.set_defaults(fn=fn)
    args = p.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
