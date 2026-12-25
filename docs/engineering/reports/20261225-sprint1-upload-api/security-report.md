# Security assessment (code mode) — 20261225-sprint1-upload-api

Author: security-engineer agent (read-only). Date: 2026-12-25. No build, no scanner, docs folder untouched. Checks: pytest 140 passed / 3 skipped / 1 xfailed; ruff clean; pyright 0.

Verdict: blocking finding SEC-001. SEC-002 and SEC-012 are high but known open items (block network deployment / G5, not G4). SEC-003, SEC-004 medium: fix or accept explicitly at G4.

## Findings
| ID | Severity | Evidence | Scenario | Fix | Owner |
|---|---|---|---|---|---|
| SEC-002 | High (known; blocks network deploy & G5) | no auth on any route (`api/routes.py:24-34`, `api/health.py:12-30`); documented open item (architecture-overview:275,302; ADR-006 OI 3) | anyone reaching the port uploads 20 MiB/request without limit | decide mTLS or OIDC client-credentials; keep private-network-only meanwhile; risk register | architect |
| SEC-001 | Medium (blocking G4) | `api/middleware.py:108` compares raw `scope["path"]`; uvicorn sets `root_path + path` (`h11_impl.py:214-225`), Starlette routes on `get_route_path` (`_utils.py:137-152`); strict xfail `tests/test_qa_gaps.py:112-136` | behind `--root-path`, multi-GB chunked body fully spooled to system temp before route 413 | match on route path (root_path stripped) or cap every HTTP request body; remove xfail | developer |
| SEC-003 | Medium | `upload_storage.py:21,59-63` fixed default dir, `mkdir(exist_ok=True)` trusts existing dir/symlink; `file_metadata.py:67,70` reopens by path | multi-user POSIX: pre-created dir → DoS, or symlink swap → size/mtime/signature oracle of readable files; symlinked dir redirects uploads and sweep | lstat check (real dir, owned by euid, `mode & 0o077 == 0`, POSIX only); metadata from open fd; optionally require `DOCINTEL_UPLOAD_TMP_DIR` in container/on-prem | developer / architect |
| SEC-004 | Medium | Starlette defaults max_files/max_fields 1000 (`requests.py:275-277`); each part spooled 1 MiB in RAM; ~2× cap disk per request; no deadline or concurrency limit (architecture-overview:287,318 "to be set") | many connections × 1000 small parts → RAM; slowloris holds spools | route `form_limits` (max_files=1, small max_fields); uvicorn `--limit-concurrency`; ingress timeouts; disk sizing = concurrency × 2 × cap | architect / developer |
| SEC-005 | Low | `api/app.py:69-75` keeps `openapi_url` when docs disabled | full contract public to unauthenticated callers | gate `openapi_url` on `docs_enabled`, or record schema as public | architect |
| SEC-006 | Low | `api/uploads.py:32,44` extension read after 255-char truncation | `"a"*251+".pdf"+".exe"` passes extension layer (MIME and magic still enforced) | reject over-long names or use untruncated suffix | developer |
| SEC-007 | Low | `config.py:20-23` TTL/interval ≥1 s, no max upload cap, relative tmp dir allowed | short TTL deletes in-flight file → 500; huge cap voids DoS bound | TTL ≥ 60 s, max cap, absolute tmp dir | developer |
| SEC-008 | Low | `logging_config.py:45-52` only app logger; uvicorn access log (raw path+query) and python-multipart parse logs bypass allow-list | uncorrelated non-allow-listed lines | `--no-access-log` (or JSON uvicorn loggers); python_multipart logger to ERROR | developer |
| SEC-012 | High (known blocker; blocks G5) | `.gitignore:17` ignores the PDF but `pyproject.toml` has no uv_build exclusion; whether uv_build honours .gitignore unverified | personal file ships in wheel/sdist | move file out of package (ADR-013), add build exclusion, verify wheel listing | developer |
| SEC-009 | Info | prefix signature only (`file_metadata.py:53-58`) | `is_supported`/`mime_type` mean "signature matched", not "valid/safe" | state in contract docs; downstream must not trust as validated | architect |
| SEC-010 | Info | correlation-ID regex blocks CRLF/injection | callers can choose/collide IDs | acceptable while only backend calls; revisit with SEC-002 | architect |
| SEC-011 | Info | version in health and OpenAPI | app version only | none | — |

Windows: mode bits ignored; mkstemp inherits dir ACL; default `%TEMP%` per-user; document that a custom shared dir inherits its ACL.

## Controls confirmed working
Early Content-Length 413 and streaming count (non-root-path); spool files closed on any exception; layered validation agreement; filenames never used as paths (basename, Cc/Cf stripped, random mkstemp names); cleanup in `finally`, cleanup failure logged without name; sweep prefix-only, no recursion, lstat semantics; fixed-string error bodies, `errors()`/detail never echoed; class-name-only exception logging, hard-coded fallback 500; settings errors name variables not values.

## Dependencies (no scanner run; all UNVERIFIED)
fastapi 0.168.3, starlette 1.11.1, pydantic 2.14.4, python-multipart 0.0.37 (post CVE-2024-24762/53981 fixes), uvicorn 0.58.0, h11 0.16.0 (post CVE-2025-43859 fix), anyio 4.16.0.

## Not verified
uv_build gitignore behaviour; real-server slowloris/concurrency; ingress/proxy behaviour; Windows ACLs on custom dir; dependency vulnerability status.
