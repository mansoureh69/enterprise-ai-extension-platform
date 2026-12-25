---
id: "DI-005"
title: "Python standard library (tempfile, mimetypes, pathlib, stat, logging, importlib.metadata)"
type: "dependency-interface"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
package: "python-stdlib"
version_constraint: ">=3.12 (requires-python)"
satisfies_fr: ["FR-001", "FR-002", "FR-003", "FR-004", "FR-006"]
satisfies_nfr: ["NFR-004", "NFR-006", "NFR-007", "NFR-008"]
constrained_by_adrs: ["ADR-002", "ADR-003", "ADR-009", "ADR-010", "ADR-011", "ADR-012"]
---

# DI-005: Python standard library

**Status:** the modules marked (built) are used in the current source; the rest are planned. Not a package-manifest entry, documented because the design is stdlib-first (ADR-002).

## Purpose
Filesystem metadata, MIME guessing, temp-file handling, logging and version lookup without third-party code.

## Classes/Methods/Functions Used
Built (`file_metadata.py`, `main.py`):
- `pathlib.Path.absolute`, `.stat`, `.suffix`, `.name`.
- `stat.S_ISREG`.
- `mimetypes.guess_type(name)`: name-based only, returns `(type, encoding)`; the result depends on the platform mime tables (on Windows possibly the registry), so it can differ per host (UNVERIFIED in detail).
- `datetime.fromtimestamp(ts, timezone.utc).isoformat()` and `datetime.now(timezone.utc)` (move to `datetime.UTC`).
- `argparse.ArgumentParser`, `parser.exit`, `json.dumps`.
- `os.stat_result.st_birthtime` via `getattr` (available on Windows and macOS for Python 3.12+; absent on Linux).

Planned:
- `tempfile.mkstemp(dir=<private service directory>)` (random names, mode 0600) plus `os.makedirs(mode=0o700)`, `os.unlink`, `os.scandir`/`stat` for the age-based orphan sweep (CS-010); on Windows an open `NamedTemporaryFile(delete=True)` cannot be reopened by name, hence `delete=False` plus explicit `os.unlink` in `finally`.
- `logging`, `contextvars.ContextVar`, `uuid.uuid4`, `re`.
- `importlib.metadata.version` and `PackageNotFoundError`.
- `os.environ`, `tomllib` (tests).

## Data Exchanged
File paths and `os.stat_result` in; dicts of strings, ints and bools out. Uploaded bytes pass through a private temp file that is deleted after each request.

## Why This Dependency
Zero install cost and stable APIs. To replace: `python-magic`/`filetype` for content sniffing (ADR-009 alternatives; native libmagic dependency rejected for now), `structlog` for logging (ADR-012 alternative); neither is needed now.
