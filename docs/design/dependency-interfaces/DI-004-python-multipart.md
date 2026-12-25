---
id: "DI-004"
title: "python-multipart"
type: "dependency-interface"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
package: "python-multipart"
version_constraint: "NOT IN MANIFEST (proposed addition; version to be verified and pinned at implementation)"
satisfies_fr: ["FR-006"]
satisfies_nfr: ["NFR-004", "NFR-009"]
constrained_by_adrs: ["ADR-006", "ADR-009", "ADR-010"]
---

# DI-004: python-multipart

**Status:** PROPOSED. Not in `pyproject.toml`, `uv.lock` or `.venv`. VERIFIED locally: the installed FastAPI (0.168.3) raises an explicit "Form data requires python-multipart" error when `File`/`Form`/`UploadFile` is used without it (`fastapi/dependencies/utils.py:114-128`). Current version and import name are UNVERIFIED (Context7 unavailable).

## Purpose
Parses `multipart/form-data` uploads for `POST /api/v1/documents/metadata` (CS-006, CS-010).

## Classes/Methods/Functions Used
No direct calls in this repo's code; used indirectly by Starlette's `Request.form()` and FastAPI's `File`/`UploadFile` parameters. Starlette's `form()` exposes `max_files`, `max_fields` and `max_part_size` (installed `starlette/requests.py:275-277`, defaults 1000, 1000, 1 MiB); the exact semantics of `max_part_size` for file parts should be checked before relying on it.

## Data Exchanged
Untrusted multipart bodies in (never filesystem paths); `UploadFile` objects (file-like, spooled) and form fields out. A security-relevant parser: keep it patched, treat its limits as a supplement to the application size cap, which is enforced during streaming (CS-010). Whether the parser buffers or spools a part before the route can enforce the cap is UNVERIFIED.

## Why This Dependency
FastAPI and Starlette delegate multipart parsing to it. To replace: accept raw `application/pdf`/`image/png` bodies (`Request.stream()`, no multipart) with the filename in a header, which would drop the dependency but change the API contract (multipart is the decided upload format, ADR-010 PROPOSED).
