---
id: "ADR-010"
title: "Multipart upload streamed to private temporary storage"
type: "adr"
status: "proposed"
version: "1.1"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-004", "NFR-005", "NFR-006", "NFR-007"]
satisfies_fr: ["FR-003", "FR-006"]
evidence: "inferred"
---

# ADR-010: Multipart upload streamed to private temporary storage

(File name keeps the original slug so cross-references stay valid.)

## Status
PROPOSED (revised 2026-12-20 per user direction). The human accepts or redirects it at the Design sign-off.

## Context
The core `get_file_metadata(path)` needs a real file path (FR-003, DI-005), but the API receives bytes. Server path leakage (ARCH-001 B2), unbounded buffering and orphaned temp files are the risks. Retention rules for uploaded documents are undefined (NFR-005).

## Decision
1. The API NEVER accepts a server filesystem path from a client. Input is a multipart file upload only.
2. We will stream each upload to private temporary storage and enforce the size limit DURING streaming (abort and discard at the first byte over the cap), after an early `Content-Length` check (ADR-009).
3. Cleanup is guaranteed on success and on failure (`try/finally`). If cleanup itself fails, the failure is handled and logged WITHOUT the filename (ADR-012). Proposed behavior: a cleanup failure never turns an already successful extraction into an unhandled 500; the response stays 200 and the leftover file is left to the orphan sweep. If processing failed, the original error is returned and the cleanup failure is only logged.
4. Orphaned temp files (crash between write and `finally`, or failed cleanup): the service uses ONE dedicated private temp directory (configurable via env, default under the system temp dir; unique random file names; restrictive permissions, directory 0700 and files 0600 on POSIX). It runs a sweep at startup and a periodic age-based sweep deleting files older than a TTL. TTL (PROPOSAL: 15 minutes) and sweep interval are PROPOSALS. The sweep never touches anything outside that directory (no following symlinks, no recursion outside it).
5. The API stays independent of the storage implementation: routes and schemas depend on a small upload-handling/storage interface (receive stream, enforce limit, yield a readable handle, dispose), never on `tempfile` paths; only `api/app.py` `create_app()` (composition root) imports and wires the concrete `TempDirUploadStore`, and `api/routes.py`/`api/uploads.py` must not. The response never contains a temp path or server path.
6. The response omits `path`. `created_at` is omitted or null for uploads (PROPOSAL). The client filename is never used as a path and never logged; whether a sanitised client name is echoed as `name` is an open assumption.
Nothing is persisted beyond the request.

## Alternatives considered
- Accept a path or JSON path reference: rejected by the user (path traversal, server file disclosure).
- Refactor core to a bytes-based `extract_metadata_from_bytes(data, filename)`: cleaner, no disk write, but changes the FR-003 contract and CLI path; a reasonable later refactor and the interface in point 5 keeps that door open.
- Buffer the whole upload in memory: simple, but defeats bounded memory.
- Persist uploads (object store or disk): needed eventually for jobs (FUTURE), but retention, encryption and tenant isolation (ENT-ADR-006) are undefined; rejected for this phase.

## Consequences
- Easier: core unchanged; bounded memory; no path leakage; storage can be swapped behind the interface.
- Accepted cost: a disk write per request; concurrent uploads consume temp disk (needs a concurrency or disk limit, see architecture-overview section 7.1); a periodic sweeper needs a runner (background task or thread inside the app); permission semantics differ on Windows dev hosts; FastAPI/Starlette multipart spooling behavior (it may spool to its own temp location before our code runs) is UNVERIFIED and must be checked when implementing.
- Linked: FR-003, FR-006, NFR-004, NFR-005, NFR-006, NFR-007.
- Required tests (ADR-014): oversized via Content-Length and via streamed overrun, cleanup after success and failure, cleanup failure, orphan sweep (old vs fresh files, nothing outside the directory), concurrent requests with no cross-request leakage.

## Open questions for the human
Answered by the user and removed: orphan cleanup policy must exist (strategy now defined); no `path` in the response.
1. UNRESOLVED: does the response echo a sanitised client filename? (logs never do.)
2. UNRESOLVED: TTL and sweep interval values (15 min proposal), and who runs the sweep (in-app background task vs external job).
3. UNRESOLVED: concurrency and temp-disk limits (numbers).
4. UNRESOLVED: behavior of Starlette's own multipart spooling (UNVERIFIED) and whether it bypasses the private directory.
5. UNRESOLVED: `created_at` omitted vs null.
