# Code review — 20261225-sprint1-upload-api

Reviewer: code-reviewer agent (independent, read-only). Date: 2026-12-25.
Checks at review time: pytest 140 passed / 3 skipped / 1 xfailed (QA DEF-001, strict), ruff clean, format clean, pyright 0 errors. `uv build` not run; personal docs folder not opened.

Verdict: no blockers; 1 major (REV-001) to fix before G4; 5 minor; 6 nits.

## Findings
| ID | Severity | Location | Finding | Suggested fix |
|---|---|---|---|---|
| REV-001 | major | `api/middleware.py:108`, `api/app.py:84-88` | Body limit compares raw `scope["path"]` to the exact route path. Under a root path / proxy prefix (`--root-path /svc`) the router still matches but the limit is skipped → Starlette spools an unbounded body to system temp before the route's cap runs. Confirmed by QA strict-xfail `tests/test_qa_gaps.py:112` (DEF-001). | Apply the cap to all HTTP requests (no route takes large bodies), or strip `root_path` before comparing; flip the xfail to pass. |
| REV-002 | minor | `api/routes.py:15-20`, `tests/snapshots/openapi.json` | 400 `validation_error` (malformed multipart, oversized part header, D-3) is reachable but not in the OpenAPI contract; generated clients (DI-006) won't parse it. | Add 400 ProblemDetails to `_PROBLEM_RESPONSES`, regenerate snapshot, update `test_api_health_openapi.py:93`. |
| REV-003 | minor | `api/uploads.py:32,44` | Truncating to 255 chars before the extension check can drop `.pdf` from a valid long name → false 415. Untested (10k case is rejected by the parser first). | Derive the suffix before truncation or truncate the stem only; add ~300-char test. |
| REV-004 | minor | `upload_storage.py:59-63` | Fixed-name default dir in system temp; `mkdir(exist_ok=True)` accepts a pre-existing dir of any owner/mode or a symlink (shared-host pre-creation attack). Not relevant in a container. | After mkdir: lstat, not a symlink, owned by current uid, `mode & 0o077 == 0` on POSIX, else ConfigError at startup. |
| REV-005 | minor | entrypoint (not yet written, D-1) | uvicorn access log is outside the allow-list and logs path + query; the leak test only captures the app logger. | Run with `--no-access-log` (or configure uvicorn loggers) when the entrypoint/Dockerfile is written. |
| REV-006 | minor | `api/app.py:30-36,59-67`; `api/middleware.py:77,135-147` | No tests for the periodic sweeper (deletion, exception survival, cancellation) or exceptions after `http.response.start`. | Sweeper test with interval 1 s and an aged file; raise-once monkeypatch; test-only streaming route that fails mid-stream. |
| REV-007 | nit | `api/middleware.py:42`; `api/errors.py:109-118` | "Outermost" is really outermost *user* middleware (ServerErrorMiddleware wraps it); `_handle_unexpected` effectively never runs. Behaviour correct. | Reword comment; mark handler as backstop or remove. |
| REV-008 | nit | `api/middleware.py:75-78` | Exception after response start is logged with the started status (e.g. 200). | Log 500 or a flag in that case. |
| REV-009 | nit | `api/middleware.py:112-117` | Early 413 logs route `unmatched` (D-5). | Pass the known route template for the log. |
| REV-010 | nit | `main.py:8-13`; `upload_storage.py:71`; `middleware.py:112` | `get_version()` reads metadata on every probe; `ensure_directory()` per upload; 413 response built per request. | `functools.cache`; drop per-upload mkdir; build 413 lazily. |
| REV-011 | nit | `file_metadata.py:70-71` vs `upload_storage.py:82-83`, `api/uploads.py:52` | Magic bytes checked twice; API `is_supported` is always true. | Acceptable; optionally pass the detected type or comment why. |
| REV-012 | nit | `api/app.py:59`; `config.py:22` | `asyncio.create_task` instead of anyio; TTL ≥ 1 s lets the sweep race in-flight files (500 FileNotFoundError). | anyio task group; minimum TTL e.g. 60 s. |

## Focus items verified
- Sync `def` route; ContextVar reaches the threadpool (anyio copies context); concurrent correlation test passes.
- Lifespan: startup sweep in a thread, periodic task, cancellation awaited, ready toggled. Sweeper untested (REV-006).
- Middleware order: correlation wraps body-limit; every 413 carries matching header and body `correlation_id` (tested).
- Body-limit overflow: `_BodyTooLarge` → FastAPI `HTTPException(400)` (`routing.py:520`) → dropped by `guarded_send` → own 413. Relies on the `exceeded` flag. If a response had started, client gets a truncated response (not reachable with the current route).
- Cleanup: `try/finally` around mkstemp covers success, FileTooLarge, InvalidFile, unexpected errors (tested); unlink failure logged without name and response unchanged (tested). Theoretical fd leak if `os.fdopen` fails.
- Error handlers: hard-coded 500 fallback tested; fixed-string details; 405 keeps `Allow`.
- OpenAPI wrapper: renames 4xx/5xx to `application/problem+json` incl. health 503; only gap is 400 (REV-002).
- CLI byte compatibility preserved (`timezone.utc` → `UTC` prints identically; byte-exact test). CLI now imports pydantic via `schemas` (startup cost only).
- Layering: AST test proves core/platform never import fastapi/starlette/api. Only `api/app.py` imports `TempDirUploadStore` (grep); test covers routes.py and uploads.py only.

## Spec deviations noted by reviewer
- CS-002 status from readiness: not done (open design item; constant "running").
- CS-004 `main(argv)`, CS-006 `/api/v1/info`: optional, not done.
- CS-007 codes for 404/405/503: implementer decision, needs human confirmation at G4.
- CS-008: adds `sweep_interval_seconds` (not in CS-008, not listed as deviation); `allowed_types` not implemented (open item).
- CS-009: adds `error_type` on unhandled-exception lines; uvicorn access log uncontrolled (REV-005).
- CS-010: early cap bypassable (REV-001); dir not verified (REV-004); concurrent-upload limit not implemented (value TBD in design).
- CS-011: `.gitignore` rules, Dockerfile, CI, wheel PDF check, coverage target not done (D-1).

## Test quality
Strong overall (RFC 9457 shape checks, correlation equality, autouse empty-dir check, multi-status log-leak test, concurrency, boundary tests, byte-exact CLI, OpenAPI snapshot, AST layering). Gaps: REV-006, REV-003, REV-005; `test_understated_content_length` covers a case h11 would not deliver; layering test misses health/errors/middleware; `test_configure_logging_level` mutates a global logger (order dependence risk).

Not checked: live uvicorn behaviour (root path, h11 Content-Length) — inferred from installed source; POSIX-only tests skipped on Windows.
