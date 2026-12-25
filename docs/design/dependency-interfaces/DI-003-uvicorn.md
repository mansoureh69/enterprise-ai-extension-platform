---
id: "DI-003"
title: "uvicorn (ASGI server)"
type: "dependency-interface"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
package: "uvicorn"
version_constraint: "NOT IN MANIFEST (proposed addition; version to be verified and pinned at implementation)"
satisfies_fr: ["FR-006"]
satisfies_nfr: ["NFR-009"]
constrained_by_adrs: ["ADR-004", "ADR-015"]
---

# DI-003: uvicorn

**Status:** PROPOSED. Not declared in `pyproject.toml`, not in `uv.lock`, not installed in `.venv`. Everything below is UNVERIFIED against current docs (Context7 unavailable here). The alternative is `fastapi[standard]`, which bundles an ASGI server and the CLI; its exact contents must be checked before choosing.

## Purpose
Runs the ASGI app inside the container (Dockerfile entrypoint, CS-011) and for local development.

## Classes/Methods/Functions Used (planned)
- CLI: `uvicorn document_intelligence_ai.api.app:create_app --factory --host 0.0.0.0 --port <port>`.
- Options to confirm: `--factory`, `--no-access-log` (avoid logging query strings), `--limit-concurrency`, `--timeout-keep-alive`, and whether any request-body size limit exists (believed none by default; unverified).
- Optionally `uvicorn.run` programmatically.

## Data Exchanged
HTTP/1.1 bytes in and out; the ASGI scope/receive/send interface to the app.

## Why This Dependency
FastAPI needs an ASGI server to serve requests. To replace: hypercorn, granian, or gunicorn with uvicorn workers; only the container entrypoint and health check command change.
