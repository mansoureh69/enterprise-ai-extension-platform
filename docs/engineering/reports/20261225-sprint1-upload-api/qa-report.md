# QA report — 20261225-sprint1-upload-api

Author: qa-engineer agent. Date: 2026-12-25. Test code only changed (new `tests/test_qa_gaps.py`); no src/ edits, no build, docs folder untouched.

Verdict: one major defect (DEF-001); no blocker in the default deployment.

## Runs (Windows 11, Python 3.12)
- Before: 135 passed, 3 skipped. After (twice, no flakes): 144 passed, 3 skipped, 1 xfailed.
- Skips: 2 symlink tests (no privilege), 1 POSIX mode-bit test. Need a Linux run.
- xfail: `test_body_limit_applies_when_served_under_root_path` (DEF-001), strict — must be un-marked when fixed.
- Coverage not measured (no pytest-cov). ruff/pyright clean on the new file.

## Tests added (`tests/test_qa_gaps.py`)
| Test | Covers |
|---|---|
| `test_unexpected_processing_error_is_500_and_cleans_up` | CS-010 cleanup on forced extraction error; CS-007 500 problem+json, no exception text/path leak |
| `test_failed_upload_with_cleanup_failure_keeps_original_error` | unlink failure keeps 422 invalid_file, one `upload_cleanup_failed` line, sweep removes leftover |
| `test_concurrent_requests_keep_their_own_correlation_id` | NFR-007.1 / CS-007: 32 parallel requests, no context bleed |
| `test_declared_mime_parameters_and_case_accepted` | layer 2 accepts `application/pdf; charset=binary`, `IMAGE/PNG` |
| `test_body_limit_applies_when_served_under_root_path` (xfail) | ADR-009/010 early cap behind a path prefix |
| `test_fr001_main_returns_none_and_script_is_registered` | FR-001.1 AC-1, FR-001.2 AC-1 |
| `test_fr002_3_module_output_is_dict_repr_with_four_keys` | FR-002.3 AC-1 |
| `test_fr003_2_extension_values` | FR-003.2 AC-1/2/3 |
| `test_fr004_cli_error_and_usage_messages` | FR-004.2 AC-1/2, FR-004.3 AC-1/2 (old stderr check could not fail) |

## Traceability summary
All in-scope FR-001..FR-006 and NFR-003/004/006/007 criteria map to tests, except:
- FR-003.3 AC-1 checked for png only (minor gap).
- FR-003.4 AC-2: test accepts `created_at=None` on Windows (weak).
- FR-003.5 AC-3, sweep symlink case: skipped on this host.
- FR-005.2, NFR-004 #5: deferred by design (FUTURE).
- FR-006.1: health at `/health/*`, requirement text says under `/api/v1` (known open item 2).
- FR-006.3: envelope is RFC 9457 (`title`/`detail`), requirement says `message` (open item 2a); 400 long-filename case doesn't assert content-type.
- NFR-003 #3 (CI): deferred (D-1). NFR-006 #3 (status reflects health): not met by design (open item 2h).
- NFR-007 #1: tenant_id/job_id absent (open item 2f).

## Test-quality notes
Weak spots left: created_at None on Windows; multiple-files test pins nothing about which part wins; 400 case lacks problem+json assertion. Not covered: client disconnect mid-upload, periodic sweeper failure path, readiness during shutdown, other body-limit path variants.

## Defects
### DEF-001 (major, recommend blocking G4) — body limit bypassed under root path
- Repro: `uv run --no-sync pytest -q tests/test_qa_gaps.py::test_body_limit_applies_when_served_under_root_path --runxfail` (200 KB PDF, cap 1000, `TestClient(app, root_path="/svc")`; uvicorn sets `scope["path"] = root_path + path`, `h11_impl.py:214`).
- Expected: middleware 413 before routing, `store.save` never called. Actual: 413 from the in-route cap after Starlette parsed and spooled the full body.
- Impact: unbounded multipart spooling to system temp in any prefixed deployment (disk/memory DoS).
- Location: `api/middleware.py:108`.

## Residual risk
POSIX modes/symlink sweep unverified here; no coverage; no real-server test; CLI prog-name check pins Python 3.12 behaviour.
