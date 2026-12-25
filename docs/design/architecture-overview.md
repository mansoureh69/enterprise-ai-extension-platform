---
id: "ARCH-001"
title: "Architecture Overview"
type: "architecture"
status: "review"
version: "1.1"
created: "2026-12-20"
author: "architecture-author-agent"
references_adrs: ["ADR-001", "ADR-002", "ADR-003", "ADR-004", "ADR-005", "ADR-006", "ADR-007", "ADR-008", "ADR-009", "ADR-010", "ADR-011", "ADR-012", "ADR-013", "ADR-014", "ADR-015"]
---

# Architecture Overview

Conventions. `ADR-nnn` = local series in `docs/design/adrs/`. `ENT-ADR-nnn` = enterprise pack in `enterprise-ai-architecture-docs/docs/decisions/` (FR/NFR texts that say "ADR-011/013/002" mean the enterprise series).

Status legend used throughout:

| Label | Meaning |
|-------|---------|
| ACCEPTED | Decision recorded and accepted (ADR-001..004, retroactive). |
| PROPOSED | Decision awaiting human sign-off (ADR-006..015). ADR-005 is marked superseded by ADR-009, but that supersession is pending acceptance because ADR-009 is itself still proposed. |
| UNVERIFIED | Claim about a third-party dependency (FastAPI, Pydantic, python-multipart, uvicorn, any future PDF parser) not checked against current docs. |
| FUTURE | Implementation requirement outside this increment (not built, not a current requirement). |

Numbers marked **(proposal)** are unvalidated. This document is in `review`; nothing here is approved.

## 1. Scope: AS-BUILT vs TARGET

| Part | Status | Serves |
|------|--------|--------|
| `__init__.py` console script | AS-BUILT | FR-001 |
| `main.py` service info | AS-BUILT | FR-002 |
| `file_metadata.py` core + CLI | AS-BUILT | FR-003, FR-004 |
| Schemas, config, errors, upload handling, API, Docker, CI, tests | TARGET (PROPOSED, not implemented) | FR-005, FR-006, NFR-001..004, NFR-006, NFR-007, NFR-009 |
| PDF structural validation, page-count validation | FUTURE | NFR-004 |

## 2. Component diagram

### 2.1 AS-BUILT (FR-001..004)

Three modules, no intra-package imports, stdlib only. `fastapi` and `pydantic` are declared in `pyproject.toml` but imported nowhere.

```
 shell: `document-intelligence-ai`        shell: python -m ...main      shell: python -m ...file_metadata <file>
        |  (console script, pyproject)          |                               |
        v                                       v                               v
 +-----------------+   (no import)    +------------------+   (no import)  +----------------------------+
 | __init__.py     |                  | main.py          |                | file_metadata.py           |
 | main():print    |                  | get_service_info |                | get_file_metadata (core)   |
 | FR-001          |                  | FR-002 (v hard-  |                | main() argparse CLI FR-004 |
 +-----------------+                  | coded "0.1.0")   |                | FR-003                     |
                                      +--------+---------+                +-------------+--------------+
                                               |                                        |
                                               v                                        v
                                   stdlib: datetime          stdlib: argparse json mimetypes stat sys datetime pathlib
                                                                                        |
                                                                                        v
                                                                         OS filesystem: Path.stat() (only I/O;
                                                                         file content is never read)
```

### 2.2 TARGET (PROPOSED: FR-005, FR-006)

```
   ASP.NET Core backend (ENT-ADR-002/003)                             CLI user
        |  multipart POST /api/v1/documents/metadata                    |
        |  GET /health/live, /health/ready (unversioned)                |
        v                                                               v
 +------------------------------------------------+          +-------------------+
 | api/ (FastAPI, ADR-006)                        |          | file_metadata.main|
 |  app.py     create_app(), middleware, handlers |          | (CLI, FR-004)     |
 |  routes.py  business router prefix=/api/v1     |          +---------+---------+
 |  health.py  /health/* router (NO prefix)       |                    |
 +--+-----+------+-------+-------+----------------+                    |
    |     |      |       |       |                                     |
    |     |      |       |       v                                     |
    |     |      |       |  upload_storage.py UploadStore (ADR-010)|
    |     |      |       |   stream + size cap + validate + cleanup    |
    |     |      |       |       |                                     |
    |     |      |       |       +--> validation.py (ADR-009)          |
    |     |      |       |       |    ext, MIME, size, agreement       |
    |     |      |       |       v                                     |
    |     |      |       |  TempDirUploadStore (impl, private dir) ---+|
    |     |      |       |       |   (only module that knows paths)   ||
    v     v      v       v       v                                    vv
 schemas  errors  config  logging_config  OS filesystem   +-------------------+
 ADR-007  ADR-008 ADR-015 ADR-012  (private temp dir)     | file_metadata.py  |
 FR-005   RFC9457 NFR-009 NFR-007                         | core (FR-003)     |
          problem                                         +-------------------+
          +json
```

Routes and schemas depend on the `UploadStore` interface only; `tempfile` paths never reach a route, a schema or a response (ADR-010). Only the store implementation and the call into the core see a filesystem path.

## 3. Layer architecture

Derived from the as-built import graph (flat, zero edges) and the proposed target. Dependency rule (NFR-008, ADR-006): arrows between api, core and platform point downward only; the core never imports `api/*`, `fastapi` or `starlette`. `schemas` (pure Pydantic models, no fastapi/starlette import) is a LEAF module importable by any layer, including the core (`file_metadata.py`) and `api/*` (user-directed decision, design-revision 2x; it does not change CLI byte-compatibility, 2m). `api/routes.py` and `api/uploads.py` must not import `TempDirUploadStore`; only `api/app.py` (the `create_app()` composition root) may.

```mermaid
flowchart TD
  subgraph L1[Interface layer - TARGET FR-006]
    API[api/app.py, api/routes.py, api/health.py]
  end
  subgraph L1b[Interface layer - AS-BUILT]
    INIT[__init__.py main FR-001]
    MAIN[main.py service info FR-002]
    CLI[file_metadata.main CLI FR-004]
  end
  subgraph L2[Contract layer - TARGET FR-005]
    SCH[schemas.py]
    ERR[errors.py - RFC 9457 problem details]
  end
  subgraph L2b[Upload layer - TARGET]
    UPL[api/uploads.py process_upload + upload_storage.py UploadStore interface]
    VAL[validation.py]
    TMP[TempDirUploadStore + sweeper]
  end
  subgraph L3[Core layer - AS-BUILT FR-003]
    CORE[file_metadata.get_file_metadata]
  end
  subgraph L4[Platform layer - TARGET]
    CFG[config.py]
    LOG[logging_config.py, correlation id]
  end
  subgraph EXT[External]
    STD[stdlib]
    FS[(Filesystem: private temp dir)]
    FA[fastapi, pydantic, uvicorn, python-multipart - UNVERIFIED]
  end
  API --> SCH
  API --> ERR
  API --> CFG
  API --> LOG
  API --> UPL
  UPL --> VAL
  TMP -.implements.-> UPL
  TMP --> FS
  TMP --> CORE
  CLI --> CORE
  CORE --> SCH
  CORE --> STD
  CORE --> FS
  API --> FA
  SCH --> FA
  MAIN --> STD
  INIT --> STD
  CORE -.must not import.-> API
  ROUTES[api/routes.py, api/uploads.py] -.must not import.-> TMP
  API -->|app.py only: create_app wires| TMP
```

`api/routes.py` and `api/uploads.py` depend on `UploadStore` only; the concrete `TempDirUploadStore` is imported and wired solely in `api/app.py` `create_app()` (the composition root, dependency injection), so the storage implementation can change without touching routes or schemas.

| Layer | Modules | Status | Serves |
|-------|---------|--------|--------|
| Interface | `__init__`, `main`, `file_metadata.main` (CLI); `api/*` | built / target | FR-001, FR-002, FR-004 / FR-006 |
| Contract | `schemas` (leaf: importable by api, core and CLI; imports neither fastapi nor starlette), `errors` | target | FR-005, NFR-006, NFR-008 |
| Upload | `api/uploads`, `upload_storage` (UploadStore interface), `validation`, `TempDirUploadStore`, sweeper | target | NFR-004 |
| Core | `file_metadata.get_file_metadata` (+ proposed `extract_metadata`; imports `schemas` only, never `api/*`, fastapi or starlette) | built | FR-003, NFR-004 |
| Platform | `config`, `logging_config` | target | NFR-004, NFR-007, NFR-009 |

Target module layout (PROPOSED; ADR-006..010, 012, 015):

```
src/document_intelligence_ai/
  __init__.py        main() console script              FR-001
  main.py            get_service_info; version via importlib.metadata (ADR-011)   FR-002, NFR-008
  file_metadata.py   core and CLI stay; CLI output byte-compatible with json.dumps(indent=2)   FR-003, FR-004
  schemas.py         FileMetadata (extra="forbid", size_bytes ge=0), ServiceInfo, Health, ProblemDetails   FR-005
  errors.py          typed exceptions -> RFC 9457 problem+json, closed `code` set  FR-006.3, NFR-006
  config.py          Settings, env prefix DOCINTEL_ (size cap, temp dir, TTL, log level)   NFR-004, NFR-009
  logging_config.py  structured JSON logging setup, correlation-id log field (ADR-012)     NFR-007
  upload_storage.py  UploadStore interface + TempDirUploadStore + sweep (framework-free)   ADR-010
  validation.py      extension / MIME / size checks and agreement rule; magic bytes via CS-003 sniff_file_type (may live inside api/uploads.py)   ADR-009
  api/uploads.py     process_upload: layered validation, streaming, cleanup           ADR-009, ADR-010
  api/errors.py      register_exception_handlers (problem+json)                       ADR-008
  api/app.py         create_app(), correlation-id + logging middleware, handlers    FR-006, NFR-007
  api/routes.py      APIRouter(prefix="/api/v1"): POST documents/metadata           FR-006.2
  api/health.py      GET /health/live, GET /health/ready (outside /api/v1)          FR-006.1
tests/               first tests (see section 8)                                    NFR-003
Dockerfile, .github/workflows/ci.yml   NFR-009, NFR-001..003 (CI Linux only, ADR-014)
```

Module split between `api/uploads.py`, `validation.py`, `upload_storage.py` and the store implementation is a design proposal; fewer files are acceptable if the interface boundary is kept.

Constraint (ADR-004, ENT-ADR-002/003): the service is stateless and does NOT mutate workflow state; the owning ASP.NET Core system holds tenants, jobs, approvals and audit. The route `POST /api/v1/documents/metadata` is distinct from the enterprise LLM route `/api/v1/documents/extractions` (roadmap week 4).

### 3.1 API surface (PROPOSED, ADR-006, ADR-007, ADR-008)

| Route | Versioned | Purpose |
|-------|-----------|---------|
| `POST /api/v1/documents/metadata` | yes | multipart upload -> `FileMetadata` JSON |
| `GET /health/live` | no | liveness, always 200 while the process serves |
| `GET /health/ready` | no | readiness, 200 or 503; for now means "app started and config validated" (proposal) |

Health is outside the versioned API because probes (Docker HEALTHCHECK, orchestrators) are infrastructure contracts, not business contract versions. Pydantic models remain the contract source; the generated OpenAPI document is the published contract, guarded by a snapshot/contract test (ADR-007). OPEN: whether `/health/*` appears in the published OpenAPI snapshot (and whether `/docs` is enabled in production) is undecided.

### 3.2 Error contract (PROPOSED, ADR-008)

Every error is `application/problem+json` per RFC 9457:

```
{ "type": "...", "title": "...", "status": 413, "detail": "<generic, safe text>",
  "instance": "<request route or id, no raw client data>",
  "code": "file_too_large", "correlation_id": "..." }
```

- Extension members: `code` (closed set: `file_too_large`, `unsupported_file_type`, `invalid_file`, `validation_error`, `internal_error`) and `correlation_id`.
- HTTP status mapping is a proposal: 413 / 415 / 400 or 422 / 422 / 500. A magic-byte mismatch or an allowed-but-disagreeing type set is `invalid_file` (ADR-009); `unsupported_file_type` is for an extension or MIME outside the allow-list. OPEN: no `code` is defined for 404/405 or the 503 not-ready response.
- `X-Correlation-ID` is set on every response, success or error; an inbound header is accepted (after format validation) or a new id is generated.
- Never exposed: stack traces, file paths, temp locations, library exception messages, client filenames. The 500 handler uses a fixed generic `detail`.
- Rejected alternative (decision log): the earlier custom envelope `{"error": {...}}`.

## 4. Caching and state architecture

- AS-BUILT: none. Every call re-runs `stat()`; no module-level mutable state, no memoization. `get_service_info` builds a fresh dict each call.
- TARGET (PROPOSED): stateless service, no cache, no database, no persisted uploads (ADR-010 rejects persistence: retention undefined, NFR-005). `Settings` is read once at startup and validated (fail fast, ADR-015, NFR-009). Per-request state is a correlation id in a `contextvars` variable (ADR-012, NFR-007) and one temp file that is deleted in `finally` (ADR-010, NFR-004).
- The one piece of shared on-disk state is the service's private temp directory (section 5.1). It holds only in-flight uploads; the orphan sweep keeps it bounded. It is never a cache and nothing reads from it across requests.

## 5. Concurrency model

- AS-BUILT: single-threaded, synchronous, blocking `stat()`; CLI is one process per call.
- TARGET (PROPOSED, ADR-006): plain `def` endpoints so FastAPI runs them in its threadpool (UNVERIFIED for the multipart/`UploadFile` interaction); blocking file I/O never runs on the event loop. Core functions are pure/re-entrant, so no locking is needed. Each request gets its own uniquely named temp file, so concurrent requests share no mutable state (tested, section 8). Horizontal scale by running more containers (ADR-015). Async job orchestration, retries and idempotency belong to the backend and roadmap week 6 (ENT-ADR-008).
- Resource bound: peak temp disk is roughly (max concurrent uploads) x (size cap). Threadpool size and an explicit concurrent-upload limit are proposals (section 9).

### 5.1 Temp storage and orphan sweep (PROPOSED, ADR-010)

- A dedicated private directory for this service, configurable via `DOCINTEL_*`, default a subdirectory under the system temp dir, created with restrictive permissions (owner only, e.g. 0700). Files get unique random names (not derived from client input).
- Guaranteed cleanup: per-request `try/finally` removes the file on success and on every failure. If removal itself fails, the error is logged (no filename, no path of client origin; correlation id only) and the request outcome is unchanged: a successful extraction still returns 200, a failed one still returns its own problem response. The leftover file is picked up by the sweep.
- Orphan sweep: (a) at startup, (b) periodically, delete files in that directory older than a TTL. TTL (e.g. 15 min) and period are **(proposal)**. The sweeper never touches paths outside the dedicated directory and does not follow symlinks out of it. Who runs the periodic sweep (in-process background task vs. external job) is open.
- Crash or SIGKILL between create and `finally` leaves an orphan; the sweep is the only recovery.

## 6. Design patterns

| Pattern | Location | Status | Serves |
|---------|----------|--------|--------|
| Small pure function + separate CLI `main()` under `__main__` guard (ADR-002) | `file_metadata.py:10-59`, `main.py:4-11` | built | FR-003, FR-004, NFR-008 |
| Console-script entry point | `__init__.py:1-2`, `pyproject.toml` | built | FR-001 |
| Fail-fast validation with `ValueError`/`OSError` | `file_metadata.py:12-19` | built | NFR-006 |
| Application factory `create_app()` (ADR-006) | `api/app.py` | target | FR-006 |
| Single-source contract: Pydantic models generate OpenAPI (ADR-007) | `schemas.py` | target | FR-005, FR-006.4 |
| Exception-to-problem+json mapping (ADR-008) | `api/errors.py` handlers, `errors.py` | target | FR-006.3, NFR-006 |
| Storage interface / dependency injection (ADR-010) | `upload_storage.py`, wired in `create_app()` | target | NFR-004 |
| Layered validation, reject on disagreement (ADR-009) | `validation.py` | target | NFR-004 |
| Stage-validate-cleanup: temp file in `try/finally` + orphan sweep (ADR-010) | `api/uploads.py`, `upload_storage.py` | target | NFR-004 |
| Correlation-id middleware + structured JSON logging (ADR-012) | `api/app.py`, `logging_config.py` | target | NFR-007 |
| Environment-driven settings (ADR-015) | `config.py` | target | NFR-009 |

Known as-built defects the design must absorb: `file_metadata.py:18` size check is effectively dead (`st_size` is always a non-negative int); `file_metadata.py:25-27` win32 `<3.12` branch is dead under `>=3.12`; `timezone.utc` triggers ruff UP017 (ADR-003 follow-up); `main.py:8` version duplicates `pyproject.toml` (ADR-011); `created_at` is `None` on Linux; the core returns the absolute `path` and puts it in `ValueError` text (`:31`, `:15`), which the API layer must never forward.

## 7. Trust Boundaries & Threats (STRIDE-lite)

Boundaries are listed only where they exist in the code (AS-BUILT) or are introduced by a proposed component (TARGET, labelled). Letters: S spoofing, T tampering, R repudiation, I information disclosure, D denial of service, E elevation of privilege.

| Boundary | What crosses it (source ref) | Threats | Mitigation |
|----------|------------------------------|---------|------------|
| B1 CLI argument to filesystem (AS-BUILT) | `argparse` `file_path` -> `Path.absolute()` -> `stat()` (`file_metadata.py:12-13,47`); `absolute()` does not resolve `..` or symlinks, `stat` follows symlinks | T, I (caller can probe any readable path; only metadata, never content) | Local operator is the trusted principal; `S_ISREG` check rejects directories/devices/FIFOs (`file_metadata.py:14`, NFR-004 #1). ACCEPTED RISK for CLI: caller already has the filesystem rights they probe. The HTTP API never takes a path (B4). |
| B2 Server path leak in output/errors (AS-BUILT, matters for TARGET) | `"path": str(path)` (`file_metadata.py:31`), `ValueError(f"Not a regular file: {path}")` (`:15`), CLI stderr (`:53`) | I | TARGET: response omits `path`; error `detail` is fixed generic text per `code`, never the exception message (ADR-010, ADR-008; NFR-004, NFR-006). Test: error bodies contain no path, no temp dir, no stack trace (ADR-014). CLI keeps current behavior (local). |
| B3 HTTP client to API (TARGET, FR-006) | multipart body, filename, declared Content-Type, Content-Length, `X-Correlation-ID` header | S (caller identity), T, R, D, E | Authn/Z delegated: service sits behind the ASP.NET Core backend on a private network, OIDC/RBAC and audit owned there (ENT-ADR-002/012); the service never mutates workflow state (ADR-004). Repudiation: every request gets a correlation id returned in `X-Correlation-ID`, in the problem body and in logs (ADR-008, ADR-012, NFR-007) so backend audit can join; inbound id is format-validated and length-capped to prevent log injection. The authN hop between backend and service is UNSPECIFIED (open item, section 10). |
| B4 Uploaded bytes to server disk/memory (TARGET) | untrusted content, claimed filename and MIME type | T (spoofed type/extension), D (oversize, many concurrent uploads, temp disk fill), E (parser exploitation, FUTURE) | No client-supplied path accepted, multipart only (ADR-010, NFR-004 #6); streamed to a private random-named file, size cap enforced during streaming plus early Content-Length check, 20 MiB **(proposal)**, env-configurable (ADR-009); layered validation: extension, declared MIME, magic bytes, size, any disagreement rejects (ADR-009; NFR-004 #2); client filename never used for storage; `finally` cleanup + startup/periodic TTL sweep bound disk use (ADR-010). No parsing or execution of content in this phase, which limits E. ACCEPTED RISK until FUTURE PDF structural validation: correct magic bytes with a malformed or hostile body pass; magic bytes are not proof of document validity. |
| B5 Application to logs (TARGET) | request metadata, exceptions | I, R | JSON request logs carry exactly the request fields correlation_id, method, route template, status, duration_ms (plus formatter envelope timestamp, level, logger, message); never original filename, content, headers or secrets (ADR-012, NFR-007). Test injects secret, body and filename and asserts none appear in logs or responses (ADR-014). Cleanup-failure logs also omit filenames. |
| B6 API error responses to client (TARGET) | problem+json bodies (`errors.py`) | I | Closed `code` set, generic `detail`, no stack trace/library text/paths/temp locations; unhandled exceptions map to `internal_error` (ADR-008, NFR-006). The sanitized client filename is NOT echoed in errors; echoing in the success body is an open assumption. |
| B7 Environment/config to process (TARGET) | `DOCINTEL_*` env vars (size cap, temp dir, TTL, log level) | T, I | Validated at startup, fail fast; no secrets baked into image or logged (ADR-015, NFR-009). A mis-set temp dir could point the sweeper at unintended files: sweeper is restricted to its own directory and refuses obviously unsafe roots (proposal, ADR-010). |
| B8 Build/packaging to artifacts (AS-BUILT defect) | resume PDF in `src/document_intelligence_ai/docs/` (not opened) would ship in wheel/sdist; not gitignored | I | ADR-013: a human moves it outside the repo (move, not delete; agents never open, move or delete personal documents), plus ignore rule and wheel/sdist listing check in CI (ADR-014); NFR-005 #1-#3. Currently NOT MET until the manual move. |
| B9 Third-party dependencies / supply chain (AS-BUILT declared, TARGET used) | `fastapi`, `pydantic`, `uvicorn`, `python-multipart` (UNVERIFIED claims), `uv.lock` | T, E | `uv sync --locked` in CI and image (ADR-001, ADR-014, ADR-015; NFR-001, NFR-008). Dependency scanning not specified; ACCEPTED RISK for now. |
| B10 Container to host (TARGET) | runtime image | E | Multi-stage image, non-root user, no secrets baked, HEALTHCHECK on `/health/live` (ADR-015, NFR-009). |

Cross-cutting STRIDE notes: spoofed type (T) is handled by rejecting on disagreement among extension, MIME and magic bytes; DoS/concurrency (D) by the streaming cap, concurrency/temp-disk limits and sweep (section 7.1); information disclosure via problem details (I) by generic details; repudiation (R) by correlation ids end to end.

No other boundaries exist: no network calls, no database, no child processes, no LLM calls in this phase (ENT-ADR-009 provider abstraction arrives in roadmap week 7; new boundaries then require a threat-model update).

### 7.1 Upload security assumptions and resource limits (PROPOSED)

Assumptions:
1. The service is reachable only from the trusted backend over a private network; authentication between backend and service is NOT yet defined (open). Without it, every control below is the only defense.
2. Content is never parsed or executed in this increment: only the first bytes are read for the magic check and `stat()` for size. PDF structural validation and page-count validation are FUTURE and will introduce a parser attack surface (parser choice not decided, UNVERIFIED/not evaluated).
3. Magic-byte validation is not proof of document validity; it only rejects obvious type mismatches.
4. The client filename and declared Content-Type are untrusted input used only for the extension and MIME consistency checks.
5. The temp directory is private to the service user (restrictive permissions) and on a volume where fill-up is tolerable (not shared with critical data).

Resource limits (all env-configurable, values are proposals unless stated):

| Limit | Value | Notes |
|-------|-------|-------|
| Max upload size | 20 MiB **(proposal)** | early Content-Length check and in-stream byte count |
| Max concurrent uploads | to be set | bounds peak temp disk = N x cap |
| Request/read timeout | to be set | server-level (uvicorn/ingress); slow-upload protection |
| Orphan TTL | 15 min **(proposal)** | sweep at startup and periodically |
| Allowed types | PDF and PNG only | other types rejected |
| Page count | none now | FUTURE requirement; the earlier 100-page figure is not a current limit |

## 8. Testing and quality (PROPOSED, ADR-014)

pytest, Ruff and pyright stay. 80% coverage is an initial quality target (proposal), not the only quality criterion. Required explicit tests: malicious uploads (spoofed extension/MIME, polyglot-style files, path-traversal and null-byte or very long filenames), malformed files, oversized files (Content-Length and streamed overrun), cleanup failures, concurrent requests (temp isolation, no cross-request leakage), API error responses (RFC 9457 shape, `X-Correlation-ID`, no stack traces), and the log-injection test of B5. CI is Linux-only initially. Remote CI is configured only after a GitHub remote exists (currently none, and the repo has zero commits). No Windows CI without a concrete compatibility requirement.

## 9. Deployment notes (PROPOSED, ADR-013, ADR-015)

Multi-stage Docker image, non-root user, environment-based configuration, HEALTHCHECK against `/health/live`. The resume PDF must be moved out of the repository by a human, not deleted; exact path: `D:\Projects\source\document-intelligence-ai\src\document_intelligence_ai\docs\mansoureh-esmaeili-resume.pdf`.

## 10. Open items and unresolved assumptions

1. Backend-to-service authentication and network topology are not specified anywhere in the repo docs.
2. Readiness meaning ("started and config valid") is a proposal; it will need to change once a DB or LLM provider is a dependency.
3. FR-006.1 (docs/requirements) places health under `/api/v1`; this design puts it at `/health/*`. Requirement text and design disagree; requirements were not edited.
   - FR-006.3 / FR-006.2 AC-2 ("error envelope" with stable code and message): design uses RFC 9457 (`title`/`detail`, no `message`). Human: amend wording, or add a `message` alias.
   - NFR-004 (size and page limits; criterion 5): page count is deferred as FUTURE, so NFR-004 is partially met in this increment.
   - NFR-004 criterion 2 (type from content, not extension or MIME): extension and MIME layers are kept but only reject on disagreement with magic bytes. Probably compatible; human to confirm.
   - NFR-001 (`ci-matrix`, OS matrix open): design decides Linux-only CI initially, no Windows without a concrete compatibility requirement.
   - FR-005.1 / FR-003.1 / FR-006.2 (also FR-004.1, US-003 AC-1): the model must carry the eight FR-003.1 keys incl. `path`; the API response omits `path`, omits/nulls `created_at` and leaves `name` open (ADR-007, ADR-010). Human: amend FR-005.1 or keep `path` internal-only.
   - NFR-007: logs SHALL carry correlation_id, tenant_id and job_id; design logs exactly five fields (ADR-012, CS-009), tenant_id/job_id only if the backend sends them. Human: amend NFR-007 or add the two fields.
   - NFR-003 criterion 3, NFR-009 criterion 5, US-009 AC-4: CI (ruff, pyright, pytest, image build, merge blocking) is deferred by ADR-014 until a GitHub remote exists (none today); no image build or merge-blocking step is designed. Same family as the NFR-001 bullet.
   - FR-002.1 AC-2 / US-002 AC-2: `status == "running"` vs CS-002 status from readiness (NFR-006 criterion 3); the requirements conflict with each other.
   - FR-003.2 AC-4, FR-003.3, US-004 AC-3, US-003 AC-4: CS-003 step 5' derives `is_supported`/`mime_type` from content in the API variant `extract_metadata` only; the as-built core stays extension/name-based unless FR-003.2/.3 are amended. Human decides.
   - FR-005.1 AC-2 (`str` timestamps vs CS-005 `datetime`, format undecided); FR-005.2 (`Document` model deferred); FR-006.4 / US-007 AC-4 (OPEN: whether `/health/*` is in the published OpenAPI snapshot, and whether `/docs` is on in production); FR-004.1 AC-2 (CLI output stays byte-compatible with `json.dumps(indent=2)`; how it is produced internally is open).
   - NFR-006 criterion 5 (timeouts, retries, idempotency), NFR-007 criterion 3 (OpenTelemetry): deferred. NFR-003 criterion 4 (security-architecture section 8 tests): only malformed-file and leak tests designed.
   - NFR-001 criteria 2, 4, 5 (pinning, tests on container image, `.vscode`) and NFR-008 criteria 3, 6 (pyproject description, extension-set literal): not addressed or partial. NFR-005 criteria 1-5 / US-011: not met until the PDF move; fixtures-vs-sdist PDF check UNVERIFIED; retention/no-training not designed.
   - Wording only: ErrorEnvelope becomes ProblemDetails, `message` becomes `title`/`detail`, "accept a document" becomes multipart. Full list with ids: `design-revision-2026-12-20.md` and `design-traceability.md` section 7 (2e to 2w).
4. Orphan TTL (15 min), sweep period, who runs the periodic sweep, concurrent-upload limit and timeouts are unset proposals.
5. Whether the success response echoes a sanitized client filename (logs never do), and whether `created_at` is null/omitted for uploads.
6. HTTP status per `code` (413/415/400|422/422/500) is a proposal; whether health routes appear in the OpenAPI snapshot (open); `code` for 404/405/503 is undefined.
7. ADR-005 is marked superseded by ADR-009, but ADR-009 is still proposed; the supersession is pending acceptance.
8. Numeric limits (20 MiB, 80% coverage) have no source requirement.
9. All third-party behavior (FastAPI threadpool/multipart streaming, python-multipart limits) is UNVERIFIED.
10. No latency/availability SLA (NFR-006) or log retention (NFR-007) is defined.
11. Fallback version string `0.0.0+unknown` (ADR-011, CS-002) is a proposal; fallback value and behaviour (silent, logged, or fail loudly) are open.
12. `allowed_types` setting (CS-008) vs the hard-coded extension/MIME/magic allow-list (ADR-009, CS-003, CS-010): whether the setting exists is open.
13. The opaque `UploadStore` handle vs `extract_metadata(path: Path)`: how the path reaches the core without leaving the store boundary is undecided.
