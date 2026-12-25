---
id: "CS-010"
title: "Upload handling and validation"
type: "component-spec"
status: "review"
version: "1.1"
created: "2026-12-20"
author: "component-spec-author-agent"
source_files: []
planned_files: ["src/document_intelligence_ai/api/uploads.py", "src/document_intelligence_ai/upload_storage.py"]
satisfies_fr: ["FR-006", "FR-003"]
satisfies_nfr: ["NFR-004", "NFR-006", "NFR-007"]
constrained_by_adrs: ["ADR-008", "ADR-009", "ADR-010", "ADR-012"]
---

# CS-010: Upload handling and validation

**Status:** PLANNED, PROPOSED (ADR-009/010). ADR-009 supersedes ADR-005 (extension-only check), pending acceptance of ADR-009. Numeric values (20 MiB, 15 min TTL, chunk size) are PROPOSALS, configurable via env (CS-008). Page-count and PDF structural validation are FUTURE.

## Description
Turns an untrusted multipart upload into validated metadata. The API NEVER accepts server filesystem paths from clients; the only input is a multipart file part. PDF and PNG only.

## Public Interface (proposed)
- Storage interface (`upload_storage.py`, framework-free, small): `UploadStore` with `save(stream, max_bytes) -> StoredUpload` (a context manager yielding an opaque handle plus the bytes needed by CS-003), guaranteed release on exit, and `sweep(older_than) -> int`. Routes and schemas depend on this interface only; they never see temp paths and the implementation (private temp directory today) can change without API change.
- `process_upload(file: UploadFile, settings: Settings, store: UploadStore) -> FileMetadata`:
  1. Layer 1, extension: client filename suffix (case-insensitive) must be `.pdf` or `.png`.
  2. Layer 2, declared MIME: part `Content-Type` must be `application/pdf` or `image/png`.
  3. Layer 4a, size, early: reject when `Content-Length` exceeds the cap (advisory; can be absent or false).
  4. Stream `file.file` in fixed chunks (proposal 64 KiB) via `store.save`, counting bytes; raise `FileTooLarge` the moment the cap is exceeded (layer 4b, authoritative).
  5. Layer 3, magic bytes: CS-003 `sniff_file_type` on the first bytes. Empty or unknown signature raises `InvalidFile`.
  6. Layers must agree: extension, declared MIME and sniffed type must all name the same type (pdf or pdf, png or png). Any disagreement is rejected (proposal, same as ADR-009: `unsupported_file_type` when extension or MIME is outside the allow-list, `invalid_file` when the types are allowed but disagree with each other or with the magic bytes, including an empty or unrecognised signature).
  7. Call CS-003 `extract_metadata(<internal path>, display_name=...)` on the stored handle; it returns `FileMetadata` (no `path`; `mime_type`/`is_supported` from detected content) and `process_upload` returns it as is. OPEN: the handle is opaque, yet `extract_metadata` takes a `Path`; the in-process mechanism that hands the path to the core without exposing it through the interface is undecided.
  8. `finally` (always): release the stored upload (see Cleanup).
- `sanitise_filename(raw: str | None) -> str`: replace `\` with `/`, take `PurePosixPath(...).name`, strip control characters and NUL, cap length (255), fallback `"upload"`. Used only if the response echoes a name (open assumption); never logged.

## Validation caveat
Magic bytes (`%PDF-`, `\x89PNG\r\n\x1a\n`) are NOT proof of document validity: they only show the leading bytes match. Real PDF structural validation (FUTURE, needs a parser; parser unchosen and not evaluated, UNVERIFIED) and page-count validation (FUTURE; the former 100-page limit is withdrawn) are NOT implemented and NOT current requirements. Nothing parses the content today, so a malformed but correctly prefixed file succeeds with metadata only.

## Internal Data Structures
Chunk-size constant; magic table (CS-003); `StoredUpload` handle (opaque, no path exposed through the interface); private directory path held inside the store implementation only.

## Key Algorithms
- Streaming byte count with no unbounded `read()`. The route is sync `def`, so read from `UploadFile.file` (a `BinaryIO`; seen in installed starlette 1.11.1 `datastructures.py:434-446`). Starlette's multipart parser has its own limits (`max_files`, `max_fields`, `max_part_size`); they supplement but do not replace the application cap. Starlette may spool the part before the route runs, so the in-stream cap bounds the copy this component makes, not necessarily the parser's own buffering (UNVERIFIED); a reverse-proxy body limit is recommended.
- Private temp storage: a dedicated service directory (`DOCINTEL_UPLOAD_TMP_DIR`, default a subdirectory under the system temp dir), created with mode `0o700`, files created via `tempfile.mkstemp(dir=...)` (random unpredictable names, mode `0o600`), never client-derived names. Nothing outside this directory is ever read, written or swept.
- Cleanup guarantee: release happens in `finally` on success, `DocumentError`, unexpected exception and client disconnect (best effort). Cleanup-failure behavior (proposal): an `OSError` during unlink is caught, logged by CS-009 as a fixed message with correlation id and no filename, and the file is left for the sweep. A cleanup failure after successful extraction does NOT change the response: the client still gets 200. A cleanup failure never masks the original error of a failed request.
- Orphan strategy: (a) startup sweep deletes files in the private directory older than the TTL (a startup sweep may use TTL 0 only if the directory is exclusive to one process; open); (b) periodic age-based sweep of files older than TTL (proposal 15 min, `DOCINTEL_UPLOAD_TTL_SECONDS`), run by a lightweight background task in the app lifespan (who runs it is an open assumption; multi-worker deployments run it per process, which is safe because deletion is idempotent). Sweep never follows symlinks and ignores entries not matching the service file pattern.

## Component Interactions
Called by the CS-006 route; raises CS-007 errors; uses CS-003, 005, 008, 009.

## Errors
`FileTooLarge` (413 proposed), `UnsupportedFileType` (415), `InvalidFile` (400 or 422); temp storage `OSError` during save becomes `internal_error` with a fixed detail. Messages are fixed strings with no path, filename or content.

## Dependencies
Stdlib `tempfile`, `os`, `pathlib` (DI-005); `UploadFile` (DI-001); `python-multipart` for form parsing (DI-004).

## Test Plan (explicit categories)
- Happy path: minimal `%PDF-1.4` bytes and PNG signature bytes give 200, response lacks `path` and any temp/server path.
- Malicious uploads: spoofed extension (text named `x.pdf`), spoofed MIME (PDF bytes sent as `image/png`, PNG bytes with `.pdf`), extension/MIME/magic disagreement pinned to the chosen error code, polyglot-style file (valid PNG signature followed by script/HTML content: accepted as PNG by magic only, test pins and documents that this is not a validity guarantee), path-traversal filenames (`../../etc/passwd`, `..\..\x.pdf`, `C:\x\y.pdf`, absolute paths), NUL bytes and control characters in filename, 10k-character filename, double extension (`x.pdf.exe`), client-supplied form field containing a server path ignored.
- Malformed files: empty file, truncated PDF/PNG signature, valid prefix with garbage body (accepted, metadata only; documents the caveat), missing `file` part, wrong field name, non-multipart body, multiple files.
- Oversized files: limit+1 bytes with a small configured cap gives 413 both when `Content-Length` is present (early reject, body not copied) and when absent or understated (chunked or lying header; streamed overrun aborts at the cap); exactly-at-limit succeeds; temp directory empty afterwards.
- Cleanup failures: monkeypatch `os.unlink` to raise `OSError`; successful upload still returns 200 and logs a fixed message with no filename; failed upload keeps its original error; leftover file removed by sweep. Temp directory empty after success, rejection (each error code) and forced exception.
- Orphan sweep: file older than TTL removed, younger kept, file outside the private directory and symlink untouched; startup sweep.
- Concurrent requests: N parallel uploads (threads against `TestClient` or a real server) with distinct bodies each get their own metadata (no cross-request leakage or temp name collisions), mixed valid and invalid concurrently, directory empty at the end.
- Logs lack content, filename and secret (CS-009 leak test); error bodies validated by CS-007 tests.

## Traceability
| Requirement | Source |
|---|---|
| NFR-004.2/.3/.4 | layered validation, magic bytes, size cap |
| NFR-004.6 | no client-supplied paths; private temp storage; sanitised name |
| FR-006.2 | success and 4xx paths |
| FR-003 | reuses core via stored handle |
| NFR-007 | no content or filename in logs |
