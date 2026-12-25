---
id: "CS-003"
title: "File metadata core"
type: "component-spec"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: ["src/document_intelligence_ai/file_metadata.py"]
satisfies_fr: ["FR-003", "FR-005"]
satisfies_nfr: ["NFR-004", "NFR-006", "NFR-008"]
constrained_by_adrs: ["ADR-002", "ADR-003", "ADR-007", "ADR-009", "ADR-010"]
---

# CS-003: File metadata core

**Status:** as-built (`get_file_metadata`, extension-only check; ADR-005, superseded by ADR-009 pending acceptance of ADR-009) plus PROPOSED changes (magic-byte layer, temp-file path, typed return). Proposed items depend on ADR-009/010, which are PROPOSED. Numeric limits are proposals. PDF structural validation and page-count validation are FUTURE and not part of this component's current scope.

## Description
Computes metadata for a local regular file from `stat()` and the file name. It does not read file content today.

## Public Interface
As-built (`file_metadata.py:10-42`):
- `get_file_metadata(file_path: str | Path) -> dict[str, str | int | bool | None]` with keys `name`, `path`, `extension`, `size_bytes`, `is_supported`, `mime_type`, `created_at`, `modified_at`.

Proposed (additive; as-built function and CLI behaviour stay until ADR-007/009 are accepted):
- `sniff_file_type(head: bytes) -> Literal["pdf", "png"] | None`: `%PDF-` prefix means pdf; `\x89PNG\r\n\x1a\n` means png.
- `extract_metadata(path: Path, *, display_name: str | None = None) -> FileMetadata` (CS-005): same logic, but `is_supported` and `mime_type` derive from the first bytes, `name` is the sanitised client filename, and `path` is not part of the returned `FileMetadata`. It returns the validated model directly; `file_metadata.py` may therefore import `schemas` (a pure-Pydantic leaf with no fastapi/starlette import, design-revision 2x; the CLI path and its output stay byte-compatible, 2m).
- Domain exceptions in `errors.py` (CS-007): `UnsupportedFileType`, `FileTooLarge`, `InvalidFile`, subclassing `ValueError` so the CLI contract is preserved.
- Alternative (ADR-010): `extract_metadata_from_bytes(data, filename)`. The temp-file route is the proposal because it leaves FR-003 unchanged.

## Validation layers (ADR-009, PROPOSED)
Supported types are PDF and PNG only. This module owns layer 3 only; layers 1, 2 and 4 live in CS-010:
1. extension (CS-010), 2. declared MIME type `Content-Type` (CS-010), 3. magic bytes (`sniff_file_type`, here), 4. size (CS-010).
Magic-byte validation is NOT proof that a file is a valid PDF or PNG; it only shows the first bytes match a signature. A truncated, corrupt or hostile file can pass it.
FUTURE (not implemented, not a current requirement): PDF structural validation once a parser is introduced (parser not chosen; it would be an attack surface and is not evaluated, UNVERIFIED); page-count validation (the earlier 100-page limit is withdrawn as a current limit).

## Internal Data Structures
Module-level supported extensions `{".pdf", ".png"}` (line 22; whether this literal stays or is derived from CS-008 `allowed_types` is open, design-revision 2r). Proposed magic table `{b"%PDF-": ("pdf", "application/pdf"), b"\x89PNG\r\n\x1a\n": ("png", "image/png")}`.

## Key Algorithms
1. `Path(file_path).absolute()` (no symlink or `..` resolution; line 12).
2. `path.stat()` follows symlinks and is the only I/O (line 13).
3. `stat.S_ISREG` check raises `ValueError("Not a regular file: <path>")` (14-15).
4. Size must be a non-negative `int` (17-19); effectively unreachable on real filesystems, kept for FR-003.6.
5. `extension = path.suffix` (original case); `is_supported` = lowercased extension in the set (21-22); `mime_type = mimetypes.guess_type(path.name)` (23).
6. `created_at = getattr(st, "st_birthtime", None)`; the `win32 and < 3.12` branch (25-27) is dead under `requires-python >=3.12`. `None` on Linux, so schemas must keep it optional. Timestamps via `datetime.fromtimestamp(ts, timezone.utc).isoformat()`.
Proposed step 5' applies to the API variant `extract_metadata` only: read at most 8 bytes and call `sniff_file_type`; `is_supported = sniffed is not None`. The as-built `get_file_metadata` (and so the CLI) keeps steps 1-6 unchanged unless the human amends FR-003.2/FR-003.3 (open, see design-revision 2i).

## Component Interactions
Called by CS-004 and CS-010. Output feeds CS-005. Must not import `api/*`, `fastapi` or `starlette`; importing the leaf `schemas` module is allowed.

## Errors
`FileNotFoundError`, `PermissionError` and other `OSError` propagate from `stat()`; `ValueError` for non-regular file and invalid size. Messages embed the absolute path, so the API layer (CS-007) must not surface them verbatim.

## Dependencies
Stdlib `argparse`, `json`, `mimetypes`, `stat`, `sys`, `datetime`, `pathlib` (DI-005).

## Test Plan
`tmp_path` fixtures with synthetic files only (never the resume PDF): pdf/png lower and upper case, `.txt`, no extension, `.tar.gz` (FR-003.2); known and unknown mime (003.3); timestamps parse with zero offset and `created_at` is None-or-string (003.4); directory raises ValueError, missing raises FileNotFoundError, symlink (skip on Windows without privilege) (003.5); monkeypatched negative and float `st_size` (003.6). Proposed (for `extract_metadata`, not the as-built core): text file named `x.pdf` not supported, truncated PNG header, empty file.

## Traceability
| Requirement | Source |
|---|---|
| FR-003.1..003.6 | `file_metadata.py:10-42` |
| NFR-004.1 | `:14-15` |
| NFR-004.2, .3 | `:21-23` (gap, fixed by proposal) |
| NFR-006.1 | `:14-19` |
| FR-005 | proposed typed return (CS-005) |
| NFR-008 | domain logic is framework-free |
