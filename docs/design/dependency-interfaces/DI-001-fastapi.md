---
id: "DI-001"
title: "FastAPI (with Starlette)"
type: "dependency-interface"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
package: "fastapi"
version_constraint: ">=0.168.3"
satisfies_fr: ["FR-006"]
satisfies_nfr: ["NFR-009", "NFR-006"]
constrained_by_adrs: ["ADR-004", "ADR-006", "ADR-007", "ADR-008"]
---

# DI-001: fastapi

**Status:** declared in `pyproject.toml`, locked at 0.168.3 (`uv.lock`), not yet imported. Starlette 1.11.1 is a transitive dependency (locked). Verification: API names below were checked against the installed source in `.venv` (fastapi 0.168.3, starlette 1.11.1), not against Context7 (unavailable here); behaviour claims about runtime semantics are UNVERIFIED unless noted.

## Purpose
HTTP framework for the Python execution service (ADR-004), OpenAPI generation (FR-006.4), request validation and routing.

## Classes/Methods/Functions Used (planned)
- `fastapi.FastAPI(...)`, `FastAPI.include_router`, `FastAPI.add_exception_handler`/`exception_handler` (present in installed `applications.py`; Starlette `add_exception_handler` at `starlette/applications.py:109`).
- `fastapi.APIRouter(prefix="/api/v1")` for business routes and a separate un-prefixed `APIRouter` for `/health/live` and `/health/ready`; route decorators with `response_model` and `responses=` (Problem Details, `application/problem+json`).
- `fastapi.UploadFile` / `File(...)` (Starlette `UploadFile` wraps `file: BinaryIO`, `filename`, `size`; `starlette/datastructures.py:434-446`).
- `fastapi.exceptions.RequestValidationError`, `starlette.exceptions.HTTPException`.
- `starlette.middleware.base.BaseHTTPMiddleware` or pure ASGI middleware for correlation id and logging (choice open; pure ASGI avoids known `BaseHTTPMiddleware` contextvar caveats, UNVERIFIED).
- `fastapi.testclient.TestClient` (requires `httpx`, a dev dependency).
- Form parsing requires `python-multipart`; FastAPI raises a clear error via `ensure_multipart_is_installed` (`fastapi/dependencies/utils.py:128`) otherwise.

## Data Exchanged
Inbound: multipart upload (untrusted bytes, client filename), headers (`X-Correlation-ID`). Outbound: JSON validated by Pydantic models (CS-005), RFC 9457 problem+json bodies and `X-Correlation-ID` header (CS-007), OpenAPI JSON.

## Why This Dependency
Mandated stack (ADR-004; ENT-ADR-003). To replace: a different ASGI framework (Litestar, Flask+apispec) would need rewriting the routing, DI, exception handlers, OpenAPI generation and the TestClient-based tests; Pydantic models (CS-005) and the core (CS-003) would be reused unchanged, which is why the core must not import FastAPI.
