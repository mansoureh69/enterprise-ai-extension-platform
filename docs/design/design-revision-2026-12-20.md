---
id: "DESIGN-REV-001"
title: "Design revision 2026-12-20: changes, consequences and unresolved assumptions"
type: "design-revision"
version: "1.0"
created: "2026-12-20"
status: "review"
author: "adr-author-agent"
---

# Design revision 2026-12-20

Applies the user's pre-sign-off adjustments. Nothing is approved or committed; Develop has not started. The human signs off.

## Status legend
- ACCEPTED: decision embodied in code or accepted by the human (ADR-001..004).
- PROPOSED: decision awaiting Design sign-off (ADR-006..015, and every CS/DI/architecture statement that depends on them). ADR-005 is `superseded` by ADR-009 at the user's request, but ADR-009 is itself proposed, so the supersession is PENDING.
- UNVERIFIED: third-party dependency or tool claim not checked against current documentation.
- FUTURE: implementation requirement outside this increment (PDF structural validation, page-count validation, OpenTelemetry, remote CI, Dockerfile and workflow files).

## Architectural changes and consequences

1. Health moved outside the versioned API: `GET /health/live`, `GET /health/ready`; business routes stay under `/api/v1` (ADR-006). Consequence: probes survive an `/api/v2`, but FR-006.1 text now disagrees with the design.
2. Errors are RFC 9457 `application/problem+json` with extension members `code` and `correlation_id`; custom envelope rejected (ADR-008). Consequence: standard client handling; a closed code set must be maintained.
3. `X-Correlation-ID` on every response (inbound accepted if format-valid, else generated) and never any stack trace, path or library text to clients (ADR-008). Consequence: generic 500 detail, so debugging relies on logs joined by correlation id.
4. Uploads are multipart only, no client-supplied server paths, streamed to private temp storage with the size cap enforced during streaming (ADR-010). Consequence: one disk write per request; temp disk and concurrency need limits.
5. Cleanup guaranteed in `try/finally`; a cleanup failure is logged without filename and never turns a successful extraction into a 500 (ADR-010). Consequence: leftovers possible, hence the sweep.
6. Orphan strategy: dedicated private directory, startup sweep plus periodic age-based sweep (TTL proposal 15 min), never outside that directory (ADR-010). Consequence: a runner for the periodic sweep is required.
7. API independent of storage: routes and schemas depend on the `UploadStore` interface only; response omits `path`, `created_at` null or omitted (ADR-010, CS-010). Consequence: the core's absolute `path` and `ValueError` text must never be forwarded.
8. Validation is layered: extension, declared MIME, magic bytes, size; PDF and PNG only; disagreement rejects (ADR-009, supersedes ADR-005). Consequence: stronger than extension-only, but the declared MIME is client-controlled and magic bytes are not proof of validity.
9. PDF structural validation and page-count validation are FUTURE; the "100 pages" limit is withdrawn as a current limit (ADR-009). Consequence: a malformed file with correct leading bytes succeeds with metadata only.
10. Logging is structured JSON with exactly `correlation_id`, `method`, `route` (template), `status`, `duration_ms`; no filenames, content or sensitive data (ADR-012). Consequence: less debugging context; extension/size logging removed.
11. Upload security assumptions and resource limits documented (architecture-overview section 7.1). Consequence: trust placement and limits are explicit but several are unset proposals.
12. Testing: pytest, Ruff, pyright kept; 80% coverage is an initial target, not the only criterion; explicit tests for malicious uploads, malformed and oversized files, cleanup failures, concurrent requests, error responses, and a leak test for secret/body/filename (ADR-014). Consequence: heavier first test suite.
13. CI is Linux-only and configured for a remote only after a GitHub remote exists (none today); no Windows job (ADR-014). Consequence: Windows-specific bugs surface only on the Windows dev host; CI does not run yet.
14. Multi-stage Docker image, non-root user, environment-based config, HEALTHCHECK on `/health/live` (ADR-015). Consequence: the Dockerfile is FUTURE (Develop); the base image tag is UNVERIFIED.
15. Resume PDF to be MOVED outside the repo by a human, never deleted; agents never open, move or delete it (ADR-013). Consequence: NFR-005 stays NOT MET until the move.
16. ADR-005 marked superseded by ADR-009; ADR-006..015 revised and proposed; ADR-014 now also carries NFR-004 (ADR index and traceability updated). Consequence: if ADR-009 is redirected, ADR-005 must be revisited.
17. Doc alignment this pass: ADR-012 field names set to the canonical five request fields (plus formatter envelope `timestamp`, `level`, `logger`, `message`); module names aligned (`upload_storage.py`, `api/uploads.py`, `api/health.py`, `api/errors.py`); traceability re-derived.
18. Pre-gate alignment (second pass): health-in-OpenAPI wording made OPEN everywhere; fallback version `0.0.0+unknown` everywhere (proposal); CLI wording changed to byte-compatible `json.dumps(indent=2)` (no `model_dump_json` claim); magic-byte mismatch and allowed-but-disagreeing types are `invalid_file`, `unsupported_file_type` only for ext/MIME outside the allow-list (ADR-009, CS-010, data-flow, architecture-overview); data-flow B.3 check order aligned to CS-010 (extension, MIME, early size); CS-003 step 5' limited to `extract_metadata`; validation.py described as ext/MIME/size/agreement with magic bytes from CS-003 `sniff_file_type`.

19. User-directed decisions (2x), design-gate fixes D1-D3 (nothing approved): (D2, option c) `schemas` (pure Pydantic, no fastapi/starlette import) is a LEAF module that the core (`file_metadata.py`) and api may import; the rule is narrowed to: core never imports `api/*`, fastapi or starlette, and arrows between api/core/platform point downward (architecture-overview section 3, CS-003, CS-005). CLI byte-compatibility (2m) is unaffected. (D3) `api/routes.py` and `api/uploads.py` must not import `TempDirUploadStore`; only `api/app.py` `create_app()` may. (D1) The upload route calls CS-003 `extract_metadata(<internal path>, ...)` which returns `FileMetadata` (no `path`; mime_type/is_supported from detected content); no dict-to-model step (data-flow B.3 step 9, B.4, B.7, CS-005). Labels: 2t = wording-only changes, 2w = `allowed_types` (next to 2r).

## Unresolved assumptions (consolidated)

Requirements conflict (complete list after the full sweep of FR-001..006, NFR-001..009, US-001..012; requirements not edited, the human decides each; ids 2..2x match design-traceability section 7)
- FR-006.1 (item 2): requirement places health under `/api/v1`; design says `/health/live` and `/health/ready` (ADR-006). Decide: amend FR-006.1 or redirect ADR-006.
- FR-006.3, FR-006.2 AC-2, NFR-006 criterion 4, US-007 AC-2 (2a): "one JSON envelope with a stable machine-readable code and message" (NFR-006/US-007: code, message, correlation id). Design: RFC 9457 `type`/`title`/`status`/`detail` plus `code` and `correlation_id`; no `message`. Decide: amend wording to RFC 9457 or require a `message` alias.
- NFR-004 statement and criterion 5, US-010 AC-3 (2b): size AND page limits before processing, PDF max page count. Design defers page count as FUTURE (ADR-009): PARTIALLY MET. Decide: accept deferral or pull in.
- NFR-004 criterion 2 and statement, US-010 AC-1 (2c): type "from actual content, not extension or MIME guess"; AC-1 "rejected as unsupported". Design keeps extension and declared-MIME layers (reject on disagreement; content decides) and returns `invalid_file` (not `unsupported_file_type`) when allowed types disagree with magic bytes, e.g. text named `x.pdf`. Probably compatible; decide.
- NFR-001 (2d): `verification_method: ci-matrix`, OS matrix an open question. Design: Linux-only CI initially (ADR-014). Decide: confirm or amend.
- FR-005.1, FR-003.1, FR-006.2, FR-004.1, US-003 AC-1 (2e): FR-005.1 requires a Pydantic model for the FR-003.1 fields (eight keys incl. `path`); FR-006.2 requires returning FR-005 validated metadata. Design omits `path` and omits/nulls `created_at` in the API response (ADR-007, ADR-010, data-flow B.4) and leaves `name` (sanitised client name vs file name) open; a CLI subclass keeps the eight keys. Decide: amend FR-005.1 or keep `path` internal-only.
- NFR-007 (2f): "logs SHALL carry correlation_id, tenant_id and job_id". Design (ADR-012, CS-009): exactly five fields; tenant_id/job_id only if the backend sends them (header names unspecified). Decide: amend NFR-007 or add the two fields.
- NFR-003 criterion 3, NFR-009 criterion 5, US-009 AC-4 (2g): CI workflow running ruff, pyright, pytest; CI builds the image; CI blocks merge on failure. ADR-014 defers remote CI until a GitHub remote exists (none today; workflow file is a PLAN only), the CI step list has no image build or container smoke test, and no merge-blocking (required checks) setup is designed. Same family as NFR-001 (2d). Decide: accept deferral, create the remote, or amend.
- FR-002.1 AC-2, US-002 AC-2, US-002 AC-5 (2h): `status == "running"` constant. CS-002 proposes `status` from readiness (to satisfy NFR-006 criterion 3, "real health check"); that contradicts the FR-002 AC while "started and config valid" is itself a weak check. The two requirements conflict with each other. Decide which wins.
- FR-003.2 AC-4, FR-003 description ("does not read file content"), FR-003.3, US-004 AC-3, US-003 AC-4 (2i): FR-003.2 `is_supported` by extension alone (text file `x.pdf` is True); `mime_type` from the name; US-004 AC-3 characterises that gap. CS-003 proposed step 5' makes only the API variant `extract_metadata` read 8 bytes and derive `is_supported` and `mime_type` from content (its proposed tests expect `x.pdf` text NOT supported there); the as-built core is unchanged. Decide: keep the core as-built and apply content checks only in the API variant `extract_metadata`, or amend FR-003.2/FR-003.3/US-004.
- FR-005.1 AC-2 (2j): model types are `str`, `int`, `bool`, `str | None` and a non-ISO timestamp is rejected. CS-005 types timestamps as `datetime`; the serialised form (`+00:00` vs `Z`) is undecided. Decide: amend types or pin `str` with an ISO validator.
- FR-005.2 AC-1/AC-2, US-006 (2k): SHOULD provide a document model with generated JSON Schema. CS-005 defers the `Document` model until a consumer exists (FUTURE). Decide: accept deferral.
- FR-006.4 AC-1, US-007 AC-4 (2l): "OpenAPI covers all endpoints". OPEN: whether `/health/*` appears in the published OpenAPI snapshot, and whether `/docs` is enabled in production, is undecided (ADR-007, CS-006, architecture-overview, data-flow and DI-006 now all say so). Decide.
- FR-004.1 AC-2 (2m): output is `json.dumps(metadata, indent=2)`. design docs now say CLI output stays byte-compatible with the current `json.dumps(..., indent=2)` format (CS-004, ADR-007, architecture-overview); the claim that it switches to `model_dump_json` was removed. How it is produced internally is open.
- NFR-006 criterion 5 and statement (2n): timeouts, retries with backoff, idempotency. Design leaves request timeouts unset and defers the rest (roadmap week 6). Deferred; also no latency/availability SLA.
- NFR-007 criterion 3 and statement (2o): OpenTelemetry traces/metrics. Design defers (FUTURE); JSON logs only.
- NFR-003 criterion 4 (2p): minimum tests per security-architecture section 8 (unauthenticated, unauthorized, cross-tenant, expired credential, webhook signature, replay, malformed file, prompt injection, secret leakage). ADR-014 specifies only malformed-file and leak tests; the rest need an auth/tenant layer the service does not have (authn unspecified). Partially met, rest deferred.
- NFR-001 criteria 2, 4, 5 (2q): dependency pinning policy (floor-only `>=`) not addressed (related: CI/Docker use `uv sync --frozen` vs `--locked`; `--locked` fails when `uv.lock` is stale and is the stricter choice, `--frozen` installs from the lock without checking it; undecided); "test suite passes on Linux container image" vs design CI on `ubuntu-latest` runner (no test stage in the image); `.vscode` pointing at system Python not addressed by any CS/ADR (ADR-001 only records the cost). Decide.
- NFR-008 criteria 3 and 6 (2r; the `allowed_types` part is labelled 2w): `pyproject.toml` description placeholder is not addressed by any CS; supported-extension set: CS-008 `allowed_types` (type names `pdf`/`png`) vs the module-level extension literal in CS-003 and the hard-coded allow-lists in ADR-009/CS-010; whether the setting exists at all is open. Partially met.
- NO CODE for 404/405 and 503 (2u): CS-007 handles `StarletteHTTPException` and CS-006 returns 503 not-ready as problem+json, but the closed `code` set (ADR-008, CS-005, CS-007) has no member for them; test matrix requires `code` in the set. Decide: add codes (public contract) or define a mapping.
- Opaque handle vs path (2v): CS-010 says `StoredUpload` exposes no path, yet CS-003 `extract_metadata(path: Path)` needs one. The in-process hand-off is undecided.
- NFR-005 criteria 1-5, US-011 AC-1/AC-2 (2s): NOT MET until a human moves the resume PDF (ADR-013). Design allows synthetic PDFs under `tests/fixtures/` (ADR-013 `!tests/fixtures/*.pdf`) while the check demands no PDF in wheel and sdist; whether the `uv_build` sdist includes `tests/` is UNVERIFIED, so the check may fail or the fixtures need exclusion. Retention and no-training rules (criteria 4-5) are not designed (nothing is persisted; only the 15-minute temp TTL proposal).

Decisions the design takes against open questions in the requirements (confirm or amend): ruff rules E,F,I,UP,B and pyright standard (NFR-002); 80% coverage target (NFR-003); 20 MiB upload cap and PDF/PNG only (NFR-004); Linux-only CI (NFR-001); readiness "started and config valid" (NFR-009); status-code and error-code taxonomy (NFR-006).

- (2t) Requirements changed in wording only (no behaviour conflict): `ErrorEnvelope`/"envelope" becomes `ProblemDetails` (FR-006.3, NFR-006, US-007); `message` becomes `title`/`detail`; FR-006.2 "accept a document" becomes multipart upload, no server paths accepted (NFR-004 criterion 6 "explicit policy" is thereby met by never accepting paths); "ADR-011/013/002/014" in requirement text mean enterprise ENT-ADR numbers, not local ADRs; `is_supported` and `mime_type` in the API derive from content (see 2i); the fallback version string is aligned to `0.0.0+unknown` in ADR-011 and CS-002 as a PROPOSAL; the fallback value and whether to fail loudly instead remain open.

Authentication
- Backend-to-service authentication and network topology are unspecified; the service is assumed reachable only from the trusted backend (private network).

Readiness
- `/health/ready` meaning ("app started and config validated") is a proposal and must change once a DB or LLM provider exists.

Response shape
- Whether the success response echoes a sanitized client filename (logs and errors never do); whether `created_at` is null or omitted for uploads.
- OPEN: whether health routes appear in the published OpenAPI snapshot, and whether `/docs` is enabled in production.
- Whether the optional `GET /api/v1/info` (CS-006) exists.

Status code mapping
- 413 file_too_large, 415 unsupported_file_type, 400 or 422 invalid_file, 422 validation_error, 500 internal_error are proposals (400 vs 422 undecided).

Numeric proposals (no source requirement)
- 20 MiB upload cap, 15 min TTL, sweep period, 64 KiB chunk size, concurrency limit, timeouts, 80% coverage target.

Orphan sweep
- Who runs the periodic sweep (in-process background task vs external job); whether the startup sweep may use TTL 0 (only if the directory is exclusive to one process).

UNVERIFIED third-party claims
- FastAPI/Starlette threadpool and multipart streaming behavior, python-multipart limits, base image tag, GitHub Actions and `setup-uv` versions, `python-magic` assessment, `pydantic-settings` API, `mimetypes` platform tables, any future PDF parser (not chosen, attack surface).

Human actions
- Move the resume PDF out of the repository (do not delete): current path `D:\Projects\source\document-intelligence-ai\src\document_intelligence_ai\docs\mansoureh-esmaeili-resume.pdf`.
- Create a GitHub remote before remote CI is configured (checked 2026-12-20: no remote, zero commits); decide whether the inert workflow file is committed beforehand.

Decisions pending
- ADR-009 acceptance (makes ADR-005's supersession final); acceptance of ADR-006..015 at Design sign-off.
- If the human rejects or redirects ADR-009, ADR-005 must be reverted to accepted.
- No latency/availability SLA (NFR-006) or log retention (NFR-007) is defined.
