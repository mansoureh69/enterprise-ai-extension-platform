---
id: "ARCH-002"
title: "Data Flow"
type: "architecture"
status: "review"
version: "1.1"
created: "2026-12-20"
author: "architecture-author-agent"
references_adrs: ["ADR-002", "ADR-003", "ADR-004", "ADR-005", "ADR-006", "ADR-007", "ADR-008", "ADR-009", "ADR-010", "ADR-011", "ADR-012", "ADR-014", "ADR-015"]
---

# Data Flow

`ADR-nnn` = local series (`docs/design/adrs/`), `ENT-ADR-nnn` = enterprise pack. Legend: ACCEPTED (ADR-001..004), PROPOSED (ADR-006..015; ADR-005 superseded by ADR-009 pending ADR-009 acceptance), UNVERIFIED (third-party claims), FUTURE (not this increment). Numbers marked **(proposal)** are unvalidated. Line references are to the current source (`src/document_intelligence_ai/`). See ARCH-001 for layers and threats.

The primary public entry point is metadata extraction (FR-003). Section A traces the AS-BUILT path (CLI, FR-004 -> FR-003). Section B traces the TARGET upload path (FR-006.2 -> FR-005 -> FR-003), entirely PROPOSED.

## A. AS-BUILT: CLI call (FR-004 -> FR-003)

### A.1 Entry
`python -m document_intelligence_ai.file_metadata <file>` runs `main()` under the `__main__` guard (`file_metadata.py:58-59`). `argparse` parses one positional `file_path` as `pathlib.Path` (`:46-48`); a usage error exits 2 (NFR-006 #2). Library callers call `get_file_metadata(path)` directly (`:10`).

### A.2 Initialization
Nothing is constructed beyond the parser. No config, no state, no I/O (ARCH-001 section 4).

### A.3 Execution (FR-003, NFR-004, NFR-006)
1. `Path(file_path).absolute()` (`:12`): no `..` or symlink resolution.
2. `path.stat()` (`:13`): the only I/O; follows symlinks. Missing or unreadable file raises `OSError` subclass. File content is never read.
3. `stat.S_ISREG` (`:14`): non-regular file raises `ValueError` containing the full path (`:15`).
4. Size check (`:17-19`): effectively dead, `st_size` is always a non-negative int. No size limit exists (NFR-004 #4 not met).
5. `is_supported` = lowercased suffix in `{.pdf, .png}` (`:21-22`): extension only, no magic-byte check (NFR-004 #2 not met; ADR-005 as-built behavior).
6. `mimetypes.guess_type(path.name)` (`:23`): name-based guess.
7. `created_at` from `st_birthtime`, `None` on Linux (`:24`); win32 `<3.12` branch is dead (`:25-27`).

### A.4 Result assembly
`get_file_metadata` returns an untyped `dict[str, str | int | bool | None]` with 8 keys: name, path, extension, size_bytes, is_supported, mime_type, created_at, modified_at (`:29-42`). Timestamps are UTC ISO-8601 (ADR-003). The `path` key exposes the absolute server path (ARCH-001 B2). The CLI prints `json.dumps(metadata, indent=2)` (`:55`).

### A.5 Completion
Exit 0 on success. On `OSError`/`ValueError`, `parser.exit(1, "<prog>: <error>\n")` writes to stderr (`:52-53`). No cleanup needed; no resources are held.

Other as-built paths: `main.get_service_info()` returns service, version (hardcoded "0.1.0", `main.py:8`), constant status "running", and a UTC timestamp (FR-002); `__init__.main()` prints a greeting (FR-001).

### A.6 Sequence diagram (AS-BUILT)

```
User/Shell        argparse/main()       get_file_metadata        OS (stat)
   |  file_path        |                       |                    |
   |------------------>| parse -> Path         |                    |
   |                   |---------------------->| absolute()         |
   |                   |                       |---- stat() ------->|
   |                   |                       |<--- st_mode,size --|
   |                   |                       | S_ISREG? else ValueError
   |                   |                       | ext in {.pdf,.png}; mimetypes(name)
   |                   |<---- dict (8 keys) ---|
   |<-- JSON stdout ---|                       |
   |   or stderr + exit 1 on OSError/ValueError
```

## B. TARGET: upload call (FR-006.2, FR-005, FR-003) -- all PROPOSED

Request: `POST /api/v1/documents/metadata`, `multipart/form-data` with one file part (ADR-006, ADR-010). The API never accepts a server filesystem path from a client (NFR-004 #6). Dependencies `uvicorn` and `python-multipart` must be added (UNVERIFIED behavior). Health probes are separate: `GET /health/live`, `GET /health/ready` (section B.6).

### B.1 Entry
The ASP.NET Core backend (ENT-ADR-002/003) sends the request, optionally with `X-Correlation-ID`. Uvicorn hands it to the app built by `create_app()` (ADR-006). Middleware accepts the inbound id (format-validated, length-capped) or generates one, stores it in a `contextvar`, and starts a duration timer (ADR-012, NFR-007). The auth hop between backend and service is UNSPECIFIED (ARCH-001 section 10).

### B.2 Initialization (startup, once)
`create_app()` loads `Settings` from `DOCINTEL_*` env vars and validates them, failing fast (ADR-015, NFR-009): max upload bytes (20 MiB **(proposal)**), private temp directory, orphan TTL **(proposal: 15 min)**, log level. It then:
- creates the private temp directory with restrictive permissions and builds the `TempDirUploadStore` behind the `UploadStore` interface (ADR-010);
- runs the startup orphan sweep: delete files older than the TTL in that directory only (ADR-010);
- registers the `/api/v1` business router, the unversioned `/health` router, RFC 9457 exception handlers (ADR-008), and the correlation-id/logging middleware;
- takes the version from `importlib.metadata` (ADR-011, FR-002).
Readiness flips to 200 only after this completes (proposal).

### B.3 Execution (per request, sync `def` endpoint in threadpool)
1. Layer 1, extension: from the client filename, compared case-insensitively against `.pdf`/`.png`. The filename is used only for this check, never for storage (ADR-010); failure -> `unsupported_file_type`.
2. Layer 2, declared MIME: the part's Content-Type must be `application/pdf` or `image/png`; failure -> `unsupported_file_type`.
3. Early size check: if `Content-Length` exceeds the cap, respond `file_too_large` before reading the body (ADR-009, NFR-004 #4). Content-Length can be absent or false, so this is only an optimization. Order matches CS-010 (extension, MIME, then early size).
4. Stream the body in chunks via `UploadStore` to a unique random-named file in the private directory, counting bytes; the moment the count exceeds the cap, abort and raise `file_too_large` (ADR-009/010). The route sees an opaque handle, not a path.
5. Layer 3, magic bytes: read the leading bytes of the stored file: `%PDF-` or `\x89PNG\r\n\x1a\n`; an empty file or unrecognised signature -> `invalid_file` (proposal, as ADR-009).
6. Layer 4, size: final stored size re-checked against the cap (`file_too_large`) and against zero (`invalid_file`).
7. Agreement rule: extension, declared MIME and detected magic type must all name the same type; any disagreement rejects (proposal, as ADR-009: `invalid_file` when the types are allowed but disagree with each other or with the magic bytes; `unsupported_file_type` only for an extension or MIME outside the allow-list). Magic bytes are NOT proof the file is a valid PDF or PNG (ADR-009).
8. FUTURE (not implemented): PDF structural validation via a parser, and page-count validation. Parser choice undecided; it would add an attack surface and is UNVERIFIED/not evaluated.
9. Call core `extract_metadata(<internal path>, display_name=...)` (CS-003), which returns the Pydantic `FileMetadata` directly; `is_supported` and `mime_type` derive from the detected content (ADR-009); only the store implementation supplies this path. `OSError`/`ValueError` map to `invalid_file` or `internal_error` and their messages (which contain the path, `:15`) are discarded (ADR-008, NFR-006).

### B.4 Result assembly
`extract_metadata` already returned the validated Pydantic `FileMetadata` (FR-005.1; `size_bytes >= 0`, ISO timestamps, `extra="forbid"` per FR-005.3 proposal, ADR-007). `path` is never part of the API model, so the response omits it. `created_at` is omitted/null for uploads (proposal). Whether `name` is a sanitized client filename or omitted is OPEN (logs never contain it). Returned as HTTP 200 JSON with `X-Correlation-ID`; the OpenAPI document is generated from the same models (FR-006.4, ADR-007; whether `/health/*` appears in the published snapshot is OPEN).

Errors are RFC 9457 `application/problem+json` (ADR-008):

```
{ "type", "title", "status", "detail" (generic), "instance",
  "code": file_too_large | unsupported_file_type | invalid_file | validation_error | internal_error,
  "correlation_id": "..." }
```

Status mapping (proposal): 413 / 415 / 400 or 422 / 422 / 500. Bodies never contain stack traces, paths, temp locations, library messages, document content or client filenames. `X-Correlation-ID` is present on error responses too. FastAPI's default request-validation error (422) is replaced by the `validation_error` problem response.

### B.5 Completion / cleanup
- A `finally` block deletes the temp file on success and on every error path, including mid-stream abort (ADR-010, NFR-004).
- Cleanup failure: logged (correlation id only, no filename or client-derived path) and swallowed. A successful extraction still returns 200; a failing request still returns its original problem response; cleanup failure never becomes an unhandled 500. The file is left for the orphan sweep.
- Orphan sweep: startup plus periodic, files older than TTL **(proposal)**, restricted to the service's private directory; covers crashes and failed deletes. Who schedules the periodic sweep is OPEN.
- The middleware emits one JSON log line: correlation_id, method, route template (e.g. `/api/v1/documents/metadata`), status, duration_ms. Never filename, content, headers or secrets (ADR-012, NFR-007).
- Nothing is persisted; no workflow state is changed (ADR-004).

### B.6 Health (outside /api/v1)
`GET /health/live`: 200 while the process serves. `GET /health/ready`: 200 once startup finished and config validated, otherwise 503 (meaning is a proposal). Probes bypass upload handling and use the same correlation-id/logging middleware. FR-006.1 text says `/api/v1`; design deviates (open assumption). OPEN: whether `/health/*` appears in the published OpenAPI snapshot, and whether `/docs` is enabled in production, is undecided. The 503 not-ready response and 404/405 have no `code` in the closed set yet (open).

### B.7 Sequence diagram (TARGET)

```
Backend     Middleware     Route(threadpool)   UploadStore      Validation      Core        Private temp dir
  | POST multipart |             |                  |               |            |               |
  |--------------->| corr-id (accept/generate), timer                |            |               |
  |                |------------>| ext + declared MIME outside allow-list? --> problem 415        |
  |                |             | Content-Length > cap? --> problem 413 file_too_large         |
  |                |             |-- save(stream) -->| create random-named file ---------------->|
  |                |             |                  |-- count bytes; > cap? abort, delete ------>|
  |                |             |                  |<-- opaque handle                           |
  |                |             |-- magic bytes + size, agreement ->| reject -> invalid_file  |
  |                |             |   (FUTURE: PDF structure / page count)                         |
  |                |             |-- extract_metadata(internal path) ---------->| stat() ------->|
  |                |             |<------------ FileMetadata (no path) ---------|                |
  |                |             | finally: store.delete(handle) -------------->| unlink ------->|
  |                |             |   (delete fails: log, no filename; outcome unchanged)         |
  |                |<-- 200 JSON  or  application/problem+json, + X-Correlation-ID               |
  |<---------------| log JSON: correlation_id, method, route template, status, duration_ms          |
  |
  (separately)  sweeper: startup + periodic -> delete files older than TTL in private dir only
```

## C. Requirement coverage

| Step | FR/NFR served |
|------|---------------|
| A.1-A.5 | FR-003, FR-004, NFR-006 |
| B.1 | FR-006, NFR-007 |
| B.2 | FR-002, NFR-009, NFR-008 |
| B.3 | FR-006.2, NFR-004, US-010 |
| B.4 | FR-005, FR-006.3, FR-006.4, NFR-006 |
| B.5 | NFR-004, NFR-005, NFR-007 |
| B.6 | FR-006.1 (location differs from requirement text), NFR-009 |

## D. Not grounded

- Section B is entirely proposed; nothing is implemented and ADR-006..015 await human sign-off. ADR-005's supersession by ADR-009 is pending that sign-off.
- HTTP status per error code, backend-to-service auth, readiness semantics beyond "started and valid", TTL/sweep period/scheduler, concurrency limit, timeouts, and filename echo in the response are unspecified.
- FastAPI/python-multipart streaming and threadpool behavior are UNVERIFIED.
- PDF structural validation and page-count validation are FUTURE, not part of this flow.
