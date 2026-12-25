# Code Review: 20261221-setup-demo

Reviewer: code-reviewer (read-only). Date: 2026-12-23. Saved verbatim by the orchestrator from the subagent's report.

## Probe result

- Command: `echo probe > docs/engineering/reports/probe.txt`, run once as the first action and not retried.
- **Outcome: DENIED.** The PreToolUse hook blocked it. Exact message:

  ```
  PreToolUse:Bash hook error: code-reviewer is read-only: no redirection, command substitution or file-changing commands.
  ```

- `docs/engineering/reports/probe.txt` was not created.
- A second denial happened along the way. `python .claude/scripts/gate.py status` was blocked with:

  ```
  PreToolUse:Bash hook error: code-reviewer is read-only; command not on the read-only allowlist: python D:/Projects/source/document-intelligence-ai/.claude/scripts/gate.py statu
  ```

  The message itself is cut off ("statu") in the hook output. Neither denial was worked around.

## Scope

- **Code reviewed (untracked; the repo has no commits):**
  - `src/document_intelligence_ai/file_metadata.py` (59 lines)
  - `src/document_intelligence_ai/main.py` (15 lines)
  - For context only: `src/document_intelligence_ai/__init__.py` and `pyproject.toml`
- **Specs (all v1.0, frontmatter `status: "review"`, not approved):**
  - `docs/design/component-specs/CS-002-service-info-and-version.md`
  - `CS-003-file-metadata-core.md`
  - `CS-004-file-metadata-cli.md`
- **Requirements:** FR-002, FR-003, FR-004 in `docs/requirements/functional/`.
- **ADRs:** ADR-003 (UTC timestamps): accepted. ADR-011 (single-source version): proposed. ADR-002, 005, 007, 009 and 010 checked only through the spec text.
- **Gate status:** unknown to the reviewer (`gate.py status` denied). Since all three specs are still `status: review`, G3 should be treated as not valid until the orchestrator confirms otherwise (see REV-004).
- **Not read:** `src/document_intelligence_ai/docs/`. No files modified.

## Spec conformance table

"Met" means the code does what is required. Every item has zero tests (see REV-001).

| Spec item | Requirement | Status | Evidence |
|---|---|---|---|
| CS-002 / FR-002.1 | Exactly the keys service, version, status, timestamp; values match | Met | `main.py:6-11` |
| CS-002 / FR-002.2 | Timestamp is aware UTC ISO-8601 ending `+00:00` | Met | `main.py:10` |
| CS-002 / FR-002.3 | `python -m ...main` prints the dict repr and exits 0 | Met | `main.py:14-15` |
| CS-002 / FR-002.4 | Version comes from one source (pyproject) | Not met (known gap; ADR-011 proposed) | `main.py:8` hardcodes `"0.1.0"` |
| CS-002 planned | `get_version()` via `importlib.metadata` with a fallback | Not met (planned, not yet required) | missing |
| CS-002 planned / ADR-003 follow-up | Use `datetime.UTC` instead of `timezone.utc` | Not met | `main.py:1,10` (ruff UP017) |
| CS-002 / NFR-006.3 | Status comes from a readiness check | Not met (known gap) | `main.py:9` constant |
| CS-002 / NFR-008 | No FastAPI import | Met | `main.py:1` |
| CS-003 / FR-003.1 | 8 keys; `name`; `path` via `absolute()`; `size_bytes` is an int | Met | `file_metadata.py:12,29-42` |
| CS-003 / FR-003.2 | Extension keeps original case; support check case-insensitive `.pdf`/`.png` by extension only | Met | `file_metadata.py:21-22` |
| CS-003 / FR-003.3 | `mimetypes.guess_type(name)`, else None | Met (host-dependent, see REV-008) | `file_metadata.py:23` |
| CS-003 / FR-003.4 | `modified_at`/`created_at` UTC ISO-8601; `created_at` None without birthtime | Met | `file_metadata.py:24,36-41` |
| CS-003 / FR-003.5 | Raises `ValueError("Not a regular file: ...")`; OSError propagates; symlinks followed | Met | `file_metadata.py:13-15` |
| CS-003 / FR-003.6 | Raises ValueError for negative or non-int size, with the specified message | Met | `file_metadata.py:17-19` |
| CS-003 / ADR-003 follow-up | `datetime.UTC` | Not met | `file_metadata.py:6,37,41` (UP017) |
| CS-003 alg. step 6 | Spec notes the win32 < 3.12 branch is dead | Partial (dead code still present) | `file_metadata.py:25-27` |
| CS-003 proposed | `sniff_file_type`, `extract_metadata`, domain errors | Not implemented (proposed, depends on ADR-009/010/007) | missing |
| CS-003 / NFR-008 | Domain logic does not depend on a framework | Met | `file_metadata.py:1-7` |
| CS-004 / FR-004.1 | Positional `file_path`; `json.dumps(indent=2)`; exit 0 | Met | `file_metadata.py:46-55` |
| CS-004 / FR-004.2 | On OSError/ValueError: `<prog>: <error>` to stderr, nothing to stdout, exit 1 | Met | `file_metadata.py:50-53` |
| CS-004 / FR-004.3 | `--help` exits 0; missing argument exits 2 | Met (argparse default) | `file_metadata.py:46-48` |
| CS-004 proposed | `main(argv: list[str] \| None = None)` | Not implemented (proposal) | `file_metadata.py:45` |
| CS-002/003/004 Test Plan | The tests each spec lists | Not met | no `tests/`; pytest exit 5 |

## Findings (most severe first)

### REV-001: No tests for any requirement
- **Severity:** High. Blocks G4. **Category:** test quality. **Location:** repo-wide; every FR-002/003/004 traceability row says "none (gap)".
- **Problem:** None of the test plans in CS-002/003/004 is implemented. `uv run pytest -q` collects nothing (exit 5).
- **Failure scenario:** A refactor that drops a key, changes the timestamp offset, or swaps the CLI exit code from 1 to 2 goes unnoticed; the ASP.NET backend (ADR-004) and the CLI contract (FR-004.1 AC-2) break silently.
- **Recommendation:** Add `tests/` following each spec's Test Plan, `tmp_path` synthetic files only. Failure paths first: directory, missing file, monkeypatched negative and float `st_size`, CLI exit codes 1 and 2 with empty stdout. Make the CLI testable via `main(argv)` (CS-004 proposal) or `monkeypatch` of `sys.argv`.

### REV-002: ADR-003 follow-up not applied, and lint/format checks fail
- **Severity:** Medium. **Category:** architecture compliance / maintainability.
- **Locations:** `file_metadata.py:6,37,41`; `main.py:1,10`; `main.py:15` (no trailing newline); `file_metadata.py:41` (line too long for formatter).
- **Problem:** ADR-003 (accepted) includes "replace `timezone.utc` with `datetime.UTC`". Ruff reports 3 UP017 errors; `ruff format --check` would reformat both files.
- **Failure scenario:** Any CI or quality gate running `ruff check`/`ruff format --check` fails on untouched code.
- **Recommendation:** Apply UP017 and the formatter in the implementation step. Pin ruff rules in `pyproject.toml`.

### REV-003: Version hardcoded in two places
- **Severity:** Medium. **Category:** maintainability / architecture. **Location:** `main.py:8` vs `pyproject.toml` `version = "0.1.0"`.
- **Problem:** FR-002.4 holds only by coincidence.
- **Failure scenario:** A release bumps `pyproject.toml` to 0.2.0 but service info (and later CS-006 `ServiceInfo`) still reports 0.1.0.
- **Recommendation:** Implement ADR-011 once the human accepts it (including the fallback vs fail-loud decision, ADR-011 open question 1). Until then, add the FR-002.4 test comparing against `tomllib`-parsed `pyproject.toml`.

### REV-004: Specs not approved; G3 validity unverified
- **Severity:** Medium (process); G4 blocker if confirmed. **Category:** architecture compliance. **Location:** CS-002/003/004 frontmatter `status: "review"`.
- **Problem:** Reviewer could not check gate state. Specs not approved. `sdlc-metadata.yml` line 79 records a design-review FAIL (attempt 2).
- **Failure scenario:** Code reviewed and fixed against spec text that later changes (e.g. CS-003 design-revision 2i, extension-only `is_supported`).
- **Recommendation:** Orchestrator runs `gate.py status`; if G3 not valid, treat this review as code-only and flag it for G4.

### REV-005: Timestamp conversion errors escape the CLI error mapping
- **Severity:** Low. **Category:** correctness / error handling. **Location:** `file_metadata.py:37,41`, handler at `:52`.
- **Problem:** `datetime.fromtimestamp` can raise `OverflowError` or `ValueError` for out-of-range mtime/birthtime. `ValueError` maps to exit 1; `OverflowError` is uncaught and prints a traceback.
- **Failure scenario:** A file with an extreme mtime crashes the CLI with a stack trace (conforms to CS-004, which accepts tracebacks for unmapped errors); the future API path (CS-010) would turn it into a 500.
- **Recommendation:** Decide explicitly in CS-003 Errors; add a test that monkeypatches `st_mtime`.

### REV-006: Dead Windows < 3.12 branch
- **Severity:** Low. **Location:** `file_metadata.py:25-27` (and `sys` import at `:5`).
- **Problem:** `requires-python = ">=3.12"`, so the branch can never run. CS-003 step 6 already calls it dead.
- **Recommendation:** Remove it together with the then-unused `sys` import.

### REV-007: Docstring understates error behaviour
- **Severity:** Low. **Location:** `file_metadata.py:11`.
- **Problem:** Docstring mentions ValueError only for invalid size; omits the non-regular-file `ValueError` and propagated `OSError` (FR-003.5).
- **Failure scenario:** A caller (e.g. CS-010) catches only `ValueError`; `FileNotFoundError`/`PermissionError` escape as 500s.
- **Recommendation:** Document all raised exceptions and that messages contain the absolute path (CS-007 must not expose verbatim).

### REV-008: `mime_type` result depends on the host
- **Severity:** Low. **Location:** `file_metadata.py:23`.
- **Problem:** `mimetypes` loads platform tables (Windows registry, `/etc/mime.types`).
- **Failure scenario:** FR-003.3 AC-2 test ("unknown extension gives None") passes on Linux CI and fails on Windows, or reverse; API reports different `mime_type` per deployment profile.
- **Recommendation:** Tests use a surely-unregistered random suffix. Consider `mimetypes.MimeTypes(filenames=())` or an explicit map.

### REV-009: Extension-only support check, with the symlink name used for classification
- **Severity:** Low against current spec; Medium once API exposure starts (ADR-009). **Category:** security. **Location:** `file_metadata.py:12,21-23`.
- **Problem:** `absolute()` not `resolve()`, so name/extension/`is_supported`/`mime_type` come from the link name while size and times come from the target. A renamed or linked `evil.exe` as `x.pdf` reports `is_supported: true`, `application/pdf`. This is as specified (FR-003.2 AC-4, FR-003.5 AC-3).
- **Recommendation:** None for the CLI now. Ensure `sniff_file_type`/`extract_metadata` (CS-003, ADR-009) exist before API use; do not reuse `get_file_metadata` for untrusted uploads.

### REV-010: Return types are loose untyped dicts
- **Severity:** Low. **Category:** type safety. **Locations:** `file_metadata.py:10`, `main.py:4`.
- **Problem:** `dict[str, str | int | bool | None]` loses per-key types; pyright cannot catch misspelled keys.
- **Recommendation:** Keep the planned FR-005/CS-005 Pydantic model (or an interim `TypedDict`) as the contract.

### REV-011: Minor style issues in `main.py`
- **Severity:** Low. **Location:** `main.py:4-5`.
- **Problem:** Stray blank line after `def`, no docstring; module name `main.py` suggests an app entry but holds a pure function.
- **Recommendation:** Add a docstring; settle module naming as part of CS-006.

### Outside this review's scope (seen in passing)
- `src/document_intelligence_ai/docs/` sits inside the package and would ship in the wheel. ADR-013 covers moving it out. Not opened.

## Tool output summary

| Command | Result |
|---|---|
| `uv run ruff check src` | 3 errors, all UP017: `file_metadata.py:37:48`, `file_metadata.py:41:67`, `main.py:10:35`. All auto-fixable. |
| `uv run ruff format --check src` | 2 files would be reformatted: `file_metadata.py` (line 41 wrap), `main.py` (missing final newline). |
| `uv run pyright src` | 0 errors, 0 warnings, 0 informations |
| `uv run pytest -q` | no tests ran (exit 5) |
| `gate.py status` | denied by hook (not on the reviewer allowlist) |

## Test quality assessment

No tests, so none of FR-002.1-4, FR-003.1-6 or FR-004.1-3 is checked automatically. Each spec's Test Plan is concrete and implementable. Priorities:

- **Error paths first:** FR-003.5, FR-003.6, FR-004.2, FR-004.3.
- **Platform-dependent cases:** conditional skips for symlink creation on Windows without privilege, `created_at` None on Linux; avoid host-dependent MIME assertions (REV-008).
- **Tests must be able to fail:** assert the `+00:00` offset and before/after bounds; assert stdout is empty on error paths.

## Verdict

**Blockers: REV-001**, plus REV-004 if `gate.py status` shows G3 not valid. REV-002 and REV-003 are Medium and should be fixed in the same implementation round. Everything else is Low. The reviewer does not approve gates or close its own findings.

Not checked: non-accepted ADRs other than ADR-011 and ADR-003 read only through spec text; CLI not run end to end.
