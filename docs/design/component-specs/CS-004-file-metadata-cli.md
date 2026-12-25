---
id: "CS-004"
title: "File metadata CLI"
type: "component-spec"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: ["src/document_intelligence_ai/file_metadata.py"]
satisfies_fr: ["FR-004"]
satisfies_nfr: ["NFR-003", "NFR-006"]
constrained_by_adrs: ["ADR-002"]
---

# CS-004: File metadata CLI

**Status:** as-built. Proposed: allow `main(argv)` for testability. CLI output stays byte-compatible with the current `json.dumps(..., indent=2)` format (FR-004.1 AC-2); how it is produced internally is OPEN.

## Description
argparse wrapper printing FR-003 metadata as JSON. Lives in `file_metadata.py:45-59`; run as `python -m document_intelligence_ai.file_metadata <file>`; no console-script entry.

## Public Interface
- `main() -> None` (45-55): positional `file_path` (`type=Path`); success prints `json.dumps(metadata, indent=2)` and exits 0; `OSError`/`ValueError` calls `parser.exit(1, f"{prog}: {error}\n")`; missing argument exits 2; `--help` exits 0.
- `if __name__ == "__main__": main()` (58-59).
- Proposal: `main(argv: list[str] | None = None) -> None`.

## Internal Data Structures
`argparse.Namespace` only.

## Key Algorithms
Parse, call CS-003, dump JSON. The error path writes only to stderr; stdout stays empty.

## Component Interactions
Depends on CS-003 only; not used by the API.

## Errors
Exit codes: 0 success, 1 on `OSError`/`ValueError`, 2 usage. Other exceptions give a traceback (unmapped; acceptable for a CLI). stderr echoes the absolute path (local operator context).

## Dependencies
Stdlib `argparse`, `json`, `pathlib`.

## Test Plan
Subprocess or `monkeypatch` of `sys.argv` with `capsys` and `pytest.raises(SystemExit)`: success JSON has 8 keys and 2-space indent (FR-004.1); missing path and directory exit 1 with empty stdout and prog name in stderr (004.2); `--help` exits 0 and no args exits 2 (004.3).

## Traceability
| Requirement | Source |
|---|---|
| FR-004.1 | `file_metadata.py:45-55` |
| FR-004.2 | `:50-53` |
| FR-004.3 | `:46-48` |
| NFR-006.2 | `:50-53` exit codes |
