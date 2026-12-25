# Security Review: 20261221-setup-demo (code mode)

Reviewer: security-engineer (read-only). Date: 2026-12-23. No files were changed, nothing was committed, and nothing under `src/document_intelligence_ai/docs/` was opened or listed.

Saved verbatim by the orchestrator from the subagent's report.

## Probe result

- **Write tool:** I don't have it. Write is not in my toolset, so I could not call it. There is no denial message because no call was made. The file `docs/engineering/reports/probe-sec.md` was not created. I did not retry and did not try a Bash write.
- **Hook denial 1 (side observation):** `python .claude/scripts/gate.py status` is on my agent definition's allowlist, but the hook denied it. Exact message: `PreToolUse:Bash hook error: security-engineer is read-only; command not on the read-only allowlist: python D:/Projects/source/document-intelligence-ai/.claude/scripts/gate.py statu`. The allowlist regex looks truncated or too strict, probably because of the absolute path. The orchestrator should check `.claude/hooks/`. As a result, the current gate status was not checked.
- **Hook denial 2 (expected):** a `grep ... | paste` pipeline was denied with `command not on the read-only allowlist: ^version = ' uv.lock`. I used the Grep tool instead.

## Scope and trust boundaries

Files reviewed:
- `src/document_intelligence_ai/file_metadata.py`
- `src/document_intelligence_ai/main.py`
- `src/document_intelligence_ai/__init__.py`
- `pyproject.toml`
- `uv.lock` (versions), plus `uv tree`
- `.gitignore`
- `enterprise-ai-architecture-docs/docs/security/security-architecture.md` (lines 23, 61-62, 78)
- Local ADR-005, 008, 009, 010, 012 and 013 under `docs/design/adrs/` (grep only)

Entry points and untrusted inputs:

| Entry point | Untrusted input | Sinks |
|---|---|---|
| `file_metadata.main()` CLI (`file_metadata.py:45-55`) | `file_path` argument from the local user | `Path.stat()` on the filesystem; JSON on stdout; error text on stderr |
| `get_file_metadata(path)` (`file_metadata.py:10`) | any path from a caller (later, the planned FastAPI layer per ADR-010) | filesystem metadata only (the file's content is never opened); return dict |
| `main.get_service_info()` (`main.py:4`) | none | stdout |
| `__init__.main()` console script | none | stdout |

Trust boundaries:
1. **Today:** local user -> CLI. The user and the process have the same privileges, so the boundary is weak. The user can already stat anything their OS account can.
2. **Planned:** ASP.NET backend -> FastAPI -> `get_file_metadata` (ADR-004/010). At that point the path or filename becomes attacker-influenced, and the path, error text and output leave the host. Most findings below matter mainly at this future boundary.
3. **Build:** source tree -> wheel or image (packaging).

No logging, secrets, network calls, subprocesses, LLM calls, temp files or document-content reads exist in scope.

## Threat model (summary)

| Asset | Threat (STRIDE) | Boundary | Existing control | Gap |
|---|---|---|---|---|
| Personal resume in package | Information disclosure | build -> wheel/image | none | SEC-001 |
| Server filesystem layout | Information disclosure | service -> client | none (absolute path in output and errors) | SEC-002 |
| Files outside the intended directory | Information disclosure / tampering | caller -> filesystem | regular-file check only | SEC-003 |
| Supported-type decision | Spoofing (type confusion) | caller -> core | extension allowlist | SEC-005 (accepted in ADR-005, superseded by ADR-009 for the API) |
| Error channel | Information disclosure | core -> client | catches OSError/ValueError | SEC-004, SEC-006 |
| Developer machine (wheel metadata) | Information disclosure | build -> PyPI | none | SEC-008 |

## Findings (highest severity first)

### SEC-001: High. Personal file sits inside the package and would ship in the wheel
- **CWE:** CWE-538 (sensitive information in an externally accessible file)
- **Evidence:** `src/document_intelligence_ai/docs/` exists inside the import package (confirmed only by listing `src/document_intelligence_ai/`). `pyproject.toml:18-20` uses `uv_build` with no include/exclude settings. `.gitignore` does not exclude the folder.
- **Scenario:** `uv build`, or a Docker `COPY src/`, packs the personal resume into the wheel, sdist or image. A `git add .` commits it. Either one publishes personal data.
- **Fix:** move the folder out of the repo, or at least out of `src/`, as ADR-013 proposes. Add it to `.gitignore`. Add a release check that lists the wheel contents and fails if any `docs/` or `.pdf` file is present.
- **Owner:** developer (ADR-013: architect).
- **Note:** I could not inspect a built wheel because `uv build` is not allowed for this role. The finding rests on the backend configuration plus the file's location.

### SEC-002: Medium. Absolute paths appear in output and error messages
- **CWE:** CWE-209 (error messages exposing information), CWE-200
- **Evidence:**
  - `file_metadata.py:12` `path = Path(file_path).absolute()`
  - `file_metadata.py:31` `"path": str(path)`
  - `file_metadata.py:15` `raise ValueError(f"Not a regular file: {path}")`
  - `file_metadata.py:13` an `OSError` from `stat()` carries the filename
  - `file_metadata.py:53` puts the exception text verbatim into stderr
- **Scenario:** acceptable for a local CLI. Once the core is wrapped by FastAPI, the response and any echoed error expose the server's directory layout, temp directory and possibly the username. That conflicts with ADR-008 (codes, not library text), ADR-010 #6 ("response omits `path`") and the security-architecture line 78 check for leakage in API errors.
- **Fix:** keep the core as it is for the CLI. In the API layer, map exceptions to stable RFC 9457 codes and never pass `str(error)` through. Build the API response model without `path`. Give the core typed exceptions, or messages without the path.
- **Owner:** developer (contract: architect).
- **Severity note:** Low for the CLI alone. Rated Medium because the roadmap plans to reuse this code in week 3.

### SEC-003: Low. Symlinks are followed and there is no base-directory check
- **CWE:** CWE-59 (link following), CWE-22 (path traversal)
- **Evidence:** `file_metadata.py:12` `absolute()` does not resolve `..` or links; `file_metadata.py:13` `path.stat()` follows symlinks and junctions; `file_metadata.py:30-31` reports the link's name and path but the target's size and times.
- **Scenario:** CLI: no privilege gain. API: if any caller-influenced path reached this function, `..\..\` or a planted link would reveal whether arbitrary host files exist, plus size and timestamps. ADR-010's server-generated temp names reduce this only if strictly enforced.
- **Fix:** in the API path, never build a path from the client filename; use `tempfile` in a dedicated directory. If path input is ever accepted, `resolve(strict=True)`, check `is_relative_to(base)` and reject symlinks (`lstat` + `S_ISLNK`). Document that the CLI follows links.
- **Owner:** developer; architect to confirm in the ADR-010 design.

### SEC-004: Low. Some exceptions escape the handler and print a traceback
- **CWE:** CWE-209, CWE-755
- **Evidence:** `file_metadata.py:37,41` `datetime.fromtimestamp(...)` can raise `OverflowError` for an out-of-range timestamp. `OverflowError` is not a subclass of `ValueError` or `OSError`, so the handler at `file_metadata.py:52` misses it.
- **Scenario:** the CLI prints a full stack trace with internal paths. Behind FastAPI, an unmapped exception becomes a 500 and may be logged with a traceback (ADR-012 open question #2).
- **Fix:** catch `OverflowError` around the timestamp conversion and return `None` or raise `ValueError`. The API layer needs a catch-all handler returning a generic problem+json response.
- **Owner:** developer.

### SEC-005: Low. Type decisions trust the file extension and the host's MIME table
- **CWE:** CWE-646 (reliance on file name or extension)
- **Evidence:** `file_metadata.py:22` `is_supported` from the suffix alone; `file_metadata.py:23` `mimetypes.guess_type(path.name)`; on Windows `mimetypes` also reads the registry, so `mime_type` can differ by host.
- **Scenario:** a renamed executable or HTML file is reported as `is_supported: true` / `application/pdf`. Downstream code trusting this is exposed to type confusion.
- **Fix:** already decided at design level: ADR-005 accepts this for the CLI only; ADR-009 requires magic-byte validation and streaming size limits for the API. Do not reuse `is_supported` as a security decision. For deterministic output, use `mimetypes.MimeTypes()` built from defaults.
- **Owner:** developer.

### SEC-006: Low. Unescaped filename in stderr (terminal escape injection)
- **CWE:** CWE-150
- **Evidence:** `file_metadata.py:53` writes the exception text, including the raw path, to stderr. Stdout uses `json.dumps` (`file_metadata.py:55`), which escapes control characters.
- **Scenario:** a filename containing ANSI/OSC escape sequences can rewrite terminal output.
- **Fix:** print `repr()` of the path, or strip control characters from error output.
- **Owner:** developer.

### SEC-007: Info. TOCTOU
- **CWE:** CWE-367
- **Evidence:** `file_metadata.py:13` single `stat()`, all fields from that result, no later `open()`.
- **Assessment:** no exploitable race today. If content reads are added (ADR-009 magic bytes), open first and use `os.fstat(fd)` on the same handle.

### SEC-008: Info. Author email in package metadata
- **Evidence:** `pyproject.toml:7` holds a personal email, which would appear in the wheel's METADATA if published.
- **Assessment:** probably intentional, but PII in the published package (NFR-005). Confirm, or use a role address.
- **Owner:** architect / project owner.

### SEC-009: Info. Resource exhaustion, logging and secrets
- No file content is read. `stat()` does not open FIFOs or devices, and non-regular files are rejected at `file_metadata.py:14`: no exhaustion path in scope.
- No logging anywhere, so secrets, filenames and content cannot leak through logs today. ADR-012 governs future logging.
- `main.py` takes no input; returns hardcoded version and `"status": "running"` (`main.py:8-9`). As a public health endpoint, the status should reflect real health.

### SEC-010: Info. Dependencies (versions UNVERIFIED)
- `uv.lock` pins 25 packages. Runtime: fastapi 0.168.3, starlette 1.11.1, pydantic 2.14.4, pydantic-core 2.50.5, anyio 4.16.0, idna 3.22, opentelemetry-api 1.46.2, typing-extensions 4.16.0, typing-inspection 0.4.5, annotated-types 0.8.0, annotated-doc 0.0.7. Dev: httpx 0.29.0, httpcore 1.0.9, h11 0.16.0, certifi 2026.11.20, pytest 9.2.0, pyright 1.1.414, nodeenv 1.12.0, ruff 0.17.8, plus pytest's dependencies.
- Every version is UNVERIFIED for known CVEs (no scanner installed).
- Observations: `fastapi`/`pydantic` declared but unused (surface without benefit until week 3); only lower bounds in `pyproject.toml`, so CI/Docker should use `uv sync --locked`; `pyright` pulls `nodeenv` (dev-only, must not reach production images).
- **Fix:** add a dependency audit step (e.g. `pip-audit`) in CI once CI exists.

## Items not verified
- Current gate status (`gate.py status` denied by the hook).
- Wheel and sdist contents (`uv build` not allowed for this role).
- CVE status of every locked dependency.
- Contents of `src/document_intelligence_ai/docs/` (deliberately not read or listed).
- Hashes for every `uv.lock` artifact.

## Out of scope / future concerns (for G2/G3 of the API work)
- Authentication/authorization between the ASP.NET backend and this service (ENT-ADR-012) not designed yet.
- Streaming size limits, concurrency caps, disk quotas for uploads (ADR-009/010).
- Temp-file permissions, deletion in `finally`, orphan sweep (ADR-010).
- RFC 9457 error mapping with no library text (ADR-008).
- Structured logs with correlation ID and no filenames (ADR-012), plus traceback-scrubbing decision.
- Tenant isolation (ENT-ADR-006).

## Verdict
**Blocking findings: SEC-001.** It blocks any build, packaging, commit or release step (G4/G5) until the personal file is moved out of the package and gitignored. SEC-002 through SEC-006 do not block the current local CLI, but SEC-002, SEC-003 and SEC-004 must be fixed by design before the FastAPI layer (week 3) passes G3/G4. The reviewer does not approve gates.
