# Progress: 20261225-sprint1-upload-api

Task: Sprint 1 — implement `POST /api/v1/documents/metadata` and the supporting components (CS-002..CS-011) per the approved design.

## Gate state (2026-12-25)
- G1 valid, G2 valid, G3 valid (approver recorded as "Your Name"; human chose to keep it).
- G4, G5 not-approved.

## Human decisions recorded
- HD-1: endpoint is `POST /api/v1/documents/metadata` (ADR-006). `/api/v1/files` dropped.
- HD-7: dependencies approved and added: `python-multipart>=0.0.37`, `uvicorn>=0.58.0` (`uv add`, 2026-12-25).
- HD-8: human confirmed the personal PDF was moved out of the repository.
- Go-ahead to implement given 2026-12-25.

## WP-0 spike: Starlette multipart spooling (installed starlette 1.11.1, fastapi 0.168.3)
Evidence from installed source:
- FastAPI parses the whole multipart body (`await request.form(**limits)`, `fastapi/routing.py:475`) BEFORE the endpoint runs. A cap enforced only inside the route cannot bound parser buffering.
- File parts go into `SpooledTemporaryFile(max_size=1 MiB)` (`starlette/formparsers.py:134,216`) in the system temp dir, not in our private directory. On POSIX the rollover file is an anonymous, already-unlinked `TemporaryFile` (mode 0600), closed by FastAPI after the request (`file_stack.push_async_callback(body.close)`), so it leaves no orphan. On Windows dev hosts it is a named temp file deleted on close.
- `max_part_size` (default 1 MiB) applies to non-file fields only (`formparsers.py:170`); file data is not limited by it.
- Starlette 1.11.1 provides `RequestBodyLimitMiddleware` (`starlette/middleware/body_limit.py`) with an early Content-Length check and a streaming byte count; FastAPI 0.168.3 exposes it as `max_body_size`. On overflow Starlette answers `PlainTextResponse("Content Too Large", 413)`, which is NOT RFC 9457 problem+json.

Conclusion (implementation decision, within ADR-009/ADR-010 "cap enforced twice: early Content-Length and counting bytes while streaming"):
1. A small pure-ASGI request-body limit middleware owned by this service (no dependency on Starlette private exception classes) enforces `max_upload_bytes + multipart overhead allowance` at the ASGI receive level, with an early Content-Length check, and answers with RFC 9457 `file_too_large` (413) and `X-Correlation-ID`. This bounds parser buffering and Starlette's spool.
2. The route copies the file part into the private `UploadStore` in 64 KiB chunks and enforces exactly `max_upload_bytes` on the file part (authoritative per-file cap).
3. Residual risk (documented, accepted by design): Starlette's own spool lives briefly in the system temp dir, bounded by (1).

## Implementation decisions on G3 open items (for human review at G4)
Taken from the design's own proposals; no gated artifact edited.
| Item | Decision | Source of proposal |
|---|---|---|
| HTTP mapping | 413 file_too_large, 415 unsupported_file_type, 422 invalid_file, 422 validation_error, 500 internal_error | ADR-008, CS-007 (400 vs 422: 422 chosen) |
| Codes for 404/405/503 | No new codes (closed set of 5 kept, CS-005). Non-domain 4xx → `validation_error`; 5xx incl. 503 not-ready → `internal_error`. HTTP status carries the distinction. | CS-007 left undecided |
| Handle vs path | `StoredUpload.apply(fn)` calls `fn(internal_path)` inside the store; no path attribute on the public interface | CS-010 open (2v) |
| `created_at` for uploads | `null` | ADR-010 proposal |
| `name` in response | sanitised client filename (`sanitise_filename`); never logged | CS-005, CS-010 |
| Health in OpenAPI | included (FR-006.4 "covering all endpoints") | ADR-007 open |
| `/docs` in production | off by default; `DOCINTEL_DOCS_ENABLED=true` enables | CS-008 `docs_enabled` |
| Size cap / TTL / chunk | 20 MiB / 900 s / 64 KiB, env-configurable | ADR-009, ADR-010, CS-010 |
| Missing or generic part Content-Type | rejected (`unsupported_file_type`) | ADR-009 open q4 proposal |
| Version fallback | `0.0.0+unknown` | ADR-011, CS-002 |
| Readiness | started and settings validated | ADR-006 proposal |
| Timestamp serialisation in API | Pydantic default for aware UTC datetimes; pinned by test | CS-005 |
| CLI output | unchanged, byte-compatible `json.dumps(..., indent=2)` | FR-004.1 AC-2 |
| Settings implementation | `os.environ` + Pydantic (no `pydantic-settings`) | CS-008 |

## Work log
- 2026-12-25: deps added; WP-0 spike done; delegated implementation to `python-developer`.
- 2026-12-25: python-developer finished deliverables 1–13 (src/, tests/, pyproject tool config). Orchestrator re-ran checks: ruff clean, format clean, pytest 135 passed / 3 skipped (POSIX-only), pyright 0 errors. G1–G3 still valid.
- 2026-12-25: verification started (qa-engineer, code-reviewer, security-engineer in parallel).
- 2026-12-25: reports saved (code-review.md, qa-report.md, security-report.md). All three independently found the same defect: body limit bypassed under root_path (REV-001 = DEF-001 = SEC-001), recommended blocking G4. QA added tests/test_qa_gaps.py (144 passed, 3 skipped, 1 strict xfail).
- 2026-12-25: fix round 1 delegated to python-developer: REV-001, REV-002 (400 in contract), REV-003/SEC-006, REV-004/SEC-003, SEC-004 form limits, SEC-007 settings bounds, REV-006 tests, nits.

- 2026-12-25: fix round 1 done by python-developer. Orchestrator re-ran: ruff clean, format clean (28 files), pytest 163 passed / 6 skipped (3 symlink-privilege, 3 POSIX owner/mode), pyright 0 errors. Orchestrator read BodyLimitMiddleware: cap now applies to every HTTP body regardless of path/root_path (REV-001/SEC-001/DEF-001 closed; former strict xfail now passes).

## Fix round 1 resolution
| Finding | Status | Where |
|---|---|---|
| REV-001 / SEC-001 / DEF-001 | fixed | `api/middleware.py` BodyLimitMiddleware on all HTTP bodies; tests in `test_qa_gaps.py`, `test_review_fixes.py` |
| REV-009 | fixed | early 413 logs route template via root_path-stripped hint |
| REV-002 | fixed | 400 ProblemDetails in contract; snapshot regenerated |
| REV-003 / SEC-006 | fixed | stem truncated, suffix kept |
| REV-004 / SEC-003 | fixed | dir lstat/owner/mode check → ConfigError at startup; metadata from fstat on open fd, no reopen by path |
| SEC-004 (form limits) | fixed | `form_limits={"max_files": 1, "max_fields": 4}` → 400 validation_error |
| SEC-007 / REV-012 (TTL) | fixed | TTL ≥ 60 s, max upload ≤ 512 MiB, absolute tmp dir |
| REV-006 | fixed | sweeper and post-start exception tests |
| REV-007, REV-008, REV-010 | fixed | comment, 500 logging after start, cached version, lazy 413, no per-upload mkdir |
| REV-011, REV-012 (anyio) | not changed (nits) | — |
| SEC-005, SEC-002, SEC-004 concurrency, SEC-009 | human decision | see below |
| SEC-008 / REV-005 | fixed in entrypoint | Dockerfile `--no-access-log`; README run command |

Behaviour changes from fix round 1 (confirm at G4): unsafe/symlinked/shared upload dir fails startup; two file parts → 400 (was 200); bodies over cap + 64 KiB → 413 on every endpoint; 400 added to contract; `StoredUpload.modified_at` added; deleting the upload dir at runtime now causes 500s until restart.
Note: review reports were written before fix round 1; no second independent review pass was run.

## Items for human decision at G4
- SEC-002 (High): no service-to-service authentication; private-network-only until decided. Architect/human.
- SEC-004 remainder: concurrency limit (`--limit-concurrency`) and ingress timeouts — design value "to be set"; belongs in entrypoint/Dockerfile (D-1).
- SEC-005: `/openapi.json` served even when docs disabled — keep public (FR-006.4) or gate on `docs_enabled`.
- SEC-008 / REV-005: `--no-access-log` must be in the entrypoint (D-1).
- SEC-009: contract docs should state `is_supported` means "signature matched", not "validated".
- CS-007 codes for 404/405/503 and the other implementation decisions above.

## Implementation deviations reported (for G4 review)
- D-1: Dockerfile, .dockerignore, .github/workflows/ci.yml, README.md not writable by python-developer (hook: src/** and tests/** only). HD-9 (2026-12-25): human chose "orchestrator writes them"; written by orchestrator from the developer's planned content, with `--no-access-log` (SEC-008) and `**/*.pdf` excluded from the image context. Docker build and CI run NOT verified locally (image pull / GitHub run needed). `--limit-concurrency` left out: value undecided in design (SEC-004, G4 item).
- D-2: ruff `extend-exclude` for .claude, docs, enterprise-ai-architecture-docs (gate.py has 32 E501 findings that may not be edited).
- D-3: 10k-char filename is rejected by the multipart parser before the route → 400 validation_error (not 415). Name never echoed.
- D-4: 422 validation_error body carries a fixed message only, no field location (ProblemDetails is extra="forbid").
- D-5: 413 from the early body-limit check logs route "unmatched" (routing never ran).

## Open issues
- BLOCKER (privacy): one PDF still exists under src/ (orchestrator count, 2026-12-25), although HD-8 said it was moved. python-developer's scratch `uv build` showed it inside both wheel and sdist (artefacts deleted immediately). No build, image or commit until the human moves it out of the package.
- CS-011 .gitignore additions (`local/`, `src/**/*.pdf`) outstanding.
- Starlette TestClient deprecates httpx in favour of httpx2 (warning only; future dev-dependency change needs approval).

## Disagreements
- None yet.
