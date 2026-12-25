---
id: "DESIGN-TRACE-001"
title: "Design traceability matrix"
type: "traceability"
version: "1.2"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
status: "review"
---

# Design traceability

Revised 2026-12-20 after the user-directed design revision (see `design-revision-2026-12-20.md`). Sections 1 to 5 are derived from the CURRENT frontmatter (`satisfies_fr`, `satisfies_nfr`, `constrained_by_adrs`, `status`, `supersedes`/`superseded_by`) of every CS, DI and ADR. Nothing here is approved.

Legend: AS-BUILT = exists in `src/`; PLANNED = design only, file does not exist. ACCEPTED = ADR-001..004. PROPOSED = ADR-006..015 (awaiting Design sign-off). ADR-005 is `superseded` by ADR-009, but ADR-009 is itself PROPOSED, so the supersession is PENDING acceptance of ADR-009. UNVERIFIED = third-party claim not checked. FUTURE = not part of this increment. Source paths are under `src/document_intelligence_ai/` unless noted.

## 1. FR -> CS / DI -> ADR -> source

| FR | CS | DI | ADR | Source | State |
|----|----|----|-----|--------|-------|
| FR-001 | CS-001, CS-011 | DI-005 | 001, 014 | `__init__.py`, `pyproject.toml` | AS-BUILT (untested) |
| FR-002 | CS-002, CS-006 | DI-005 | 003, 006, 011 | `main.py`; health in `api/health.py` (`/health/live`, `/health/ready`, outside `/api/v1`) | AS-BUILT service info; PLANNED version source + health |
| FR-003 | CS-003, CS-010 | DI-005 | 002, 003, 005, 009, 010 | `file_metadata.py`; `api/uploads.py`, `upload_storage.py` | AS-BUILT core (extension-only check); PLANNED layered upload validation |
| FR-004 | CS-004 | DI-005 | 002 | `file_metadata.py` (`main`) | AS-BUILT |
| FR-005 | CS-003, CS-005 | DI-002, DI-006 | 003, 004, 007 | `schemas.py` | PLANNED |
| FR-006 | CS-005, CS-006, CS-007, CS-008, CS-009, CS-010, CS-011 | DI-001, DI-002, DI-003, DI-004, DI-005, DI-006 | 004, 006, 007, 008, 009, 010, 012, 013, 015 | `api/*` (`app.py`, `routes.py`, `health.py`, `uploads.py`, `errors.py`), `errors.py`, `upload_storage.py`, `config.py`, `logging_config.py` | PLANNED |

ADR-005 appears under FR-003 as the as-built (superseded) check; the live constraint is ADR-009.

## 2. NFR -> CS / DI -> ADR

| NFR | CS / DI | ADR | State |
|-----|---------|-----|-------|
| NFR-001 | CS-011 | 001, 014, 015 | partial (lockfile yes, CI no; no git remote) |
| NFR-002 | CS-001, CS-005, CS-011 | 014 | PLANNED (3 ruff errors today) |
| NFR-003 | CS-001, CS-004, CS-006, CS-011 | 002, 006, 014 | PLANNED (no tests) |
| NFR-004 | CS-003, CS-007, CS-008, CS-010, DI-002, DI-004, DI-005, DI-006 | 005 (superseded), 008, 009, 010, 012, 014, 015 | PLANNED; NOT MET today (extension-only check, ADR-005) |
| NFR-005 | CS-011 | 010, 013, 014 | NOT MET (resume PDF in package until a human moves it, ADR-013) |
| NFR-006 | CS-002, CS-003, CS-004, CS-006, CS-007, CS-010, DI-001, DI-005, DI-006 | 002, 003, 004, 006, 007, 008, 009, 010, 012 | partial (CLI errors only) |
| NFR-007 | CS-007, CS-009, CS-010, DI-005, DI-006 | 008, 010, 012 | PLANNED |
| NFR-008 | CS-002, CS-003, CS-005, DI-002, DI-005 | 001, 002, 003, 004, 007, 011 | partial |
| NFR-009 | CS-006, CS-008, CS-011, DI-001, DI-002, DI-003, DI-004 | 001, 004, 006, 013, 015 | PLANNED |

## 3. DI -> FR / NFR

| DI | FR | NFR | State |
|----|----|-----|-------|
| DI-001 FastAPI (with Starlette) | FR-006 | NFR-009, NFR-006 | declared, unused |
| DI-002 Pydantic v2 | FR-005, FR-006 | NFR-004, NFR-008, NFR-009 | declared, unused |
| DI-003 uvicorn (ASGI server) | FR-006 | NFR-009 | not declared |
| DI-004 python-multipart | FR-006 | NFR-004, NFR-009 | not declared (UNVERIFIED limits/behavior) |
| DI-005 Python standard library (tempfile, mimetypes, pathlib, stat, logging, importlib.metadata) | FR-001, FR-002, FR-003, FR-004, FR-006 | NFR-004, NFR-006, NFR-007, NFR-008 | AS-BUILT (tempfile parts PLANNED) |
| DI-006 Contract toward the ASP.NET Core backend (OpenAPI over HTTP) | FR-006, FR-005 | NFR-006, NFR-007, NFR-004 | PLANNED, unverified against backend |

## 4. ADR -> NFR

| ADR | Status | Supersedes / superseded by | NFR |
|-----|--------|----------------------------|-----|
| 001 | accepted | - | 001, 008, 009 |
| 002 | accepted | - | 003, 006, 008 |
| 003 | accepted | - | 006, 008 |
| 004 | accepted | - | 006, 008, 009 |
| 005 | superseded | superseded by ADR-009 (pending ADR-009 acceptance) | 004 (not met) |
| 006 | proposed | - | 003, 006, 009 |
| 007 | proposed | - | 006, 008 |
| 008 | proposed | - | 004, 006, 007 |
| 009 | proposed | supersedes ADR-005 | 004, 006 |
| 010 | proposed | - | 004, 005, 006, 007 |
| 011 | proposed | - | 008 |
| 012 | proposed | - | 004, 006, 007 |
| 013 | proposed | - | 005, 009 |
| 014 | proposed | - | 001, 002, 003, 004, 005 |
| 015 | proposed | - | 009, 004, 001 |

## 5. Component -> ADR constraints (from `constrained_by_adrs`)

No component is constrained by ADR-005 (superseded); ADR-009 replaces it as the live constraint.

| Component | Constrained by |
|-----------|----------------|
| CS-001 | 001 |
| CS-002 | 003, 004, 011 |
| CS-003 | 002, 003, 007, 009, 010 |
| CS-004 | 002 |
| CS-005 | 004, 007, 008 |
| CS-006 | 004, 006, 007, 008, 012, 015 |
| CS-007 | 008, 012 |
| CS-008 | 009, 010, 015 |
| CS-009 | 012 |
| CS-010 | 008, 009, 010, 012 |
| CS-011 | 001, 013, 014, 015 |
| DI-001 | 004, 006, 007, 008 |
| DI-002 | 004, 007 |
| DI-003 | 004, 015 |
| DI-004 | 006, 009, 010 |
| DI-005 | 002, 003, 009, 010, 011, 012 |
| DI-006 | 004, 006, 007, 008 |

## 6. Verification

- Every FR-001..006 appears in at least one CS `satisfies_fr`: yes.
- Every NFR-001..009 appears in at least one CS or DI `satisfies_nfr`: yes (NFR-001 and NFR-005 only via CS-011).
- Every `constrained_by_adrs` entry exists and is not superseded or deprecated: yes (checked 2026-12-20; ADR-005 appears in no constraint list).
- Every ADR is accepted (001-004), superseded (005, by ADR-009, pending ADR-009 acceptance) or proposed (006-015, awaiting sign-off). `adrs/README.md` table matches ADR frontmatter (status, supersedes, FR, NFR).
- Every ADR/CS/DI id cited in body text exists (ADR-001..015, CS-001..011, DI-001..006); relative `.md` links under `docs/design/` resolve (CS-007 file is `CS-007-problem-details-and-correlation.md`).
- Gaps: NFR-004 and NFR-005 are not met as-built; CS-011 is the sole carrier of NFR-001 and NFR-005; DI-006 is unverified against the backend; ADR-009 and ADR-006..015 are not yet accepted.

## 7. Id, reference and wording mismatches

Resolved 2026-12-20 (this pass):

- Health paths are `/health/live` and `/health/ready` everywhere in design docs; `/api/v1/health/*` appears only as a rejected alternative (ADR-006) or a negative test (CS-006).
- ADR-012 log field names aligned to the canonical set `correlation_id`, `method`, `route`, `status`, `duration_ms` (matches CS-009, architecture-overview, data-flow). ADR-012 had `status_code` and `duration`.
- Module names aligned: `upload_storage.py` (UploadStore, store implementation, sweep), `api/uploads.py` (process_upload), `validation.py` (optional helper, may live in `api/uploads.py`), `api/health.py` (added to CS-006 `planned_files`), `api/errors.py`. architecture-overview previously showed a top-level `uploads.py`.
- ADR-014 NFR-004 present in frontmatter and README; ADR-005 shown as superseded in all tables.

Resolved in the second pre-gate pass (2026-12-20):

- Health in OpenAPI is OPEN in ADR-007, CS-006, DI-006, architecture-overview, data-flow and design-revision (was: ADR-007 listed, CS-006 open).
- Fallback version string `0.0.0+unknown` in ADR-011 and CS-002 (proposal; value/behaviour open).
- CLI wording: byte-compatible with `json.dumps(indent=2)`; no `model_dump_json` claim (ADR-007, CS-004, architecture-overview).
- Magic-byte mismatch returns `invalid_file` (data-flow said `invalid_file` or `unsupported_file_type`); CS-010 step 6 aligned to ADR-009; data-flow B.3 check order aligned to CS-010.
- CS-003 step 5' applies to `extract_metadata`, not the as-built core; `validation.py` described consistently (magic bytes via CS-003).
- ADR-012 request fields are exactly five plus formatter envelope fields (as CS-009); ADR-010 reference to the assumptions doc points to architecture-overview section 7.1.
- Matrices 1 to 5 re-derived from frontmatter this pass: no differences found.

Open:

1. `docs/requirements` text saying "ADR-011/013/002" means enterprise ENT-ADR numbers; do not read them as local ADRs. Bare `ADR-002/003/013` hits in CS-006, DI-001, DI-006, CS-009 are `ENT-ADR-nnn` references.
2. Requirements text FR-006.1 places health under `/api/v1`; the design puts it at `/health/*`. Not edited (out of scope), flagged as unresolved.
2a. FR-006.3 / FR-006.2 AC-2 / NFR-006 criterion 4 / US-007 AC-2 require an envelope with a stable code and `message`; design uses RFC 9457 (`title`/`detail`, no `message`). Amend requirement wording or add a `message` alias (design does not).
2b. NFR-004 (size AND page limits; criterion 5 page count): page count deferred as FUTURE, so NFR-004 is partially met / deferred in this increment.
2c. NFR-004 criterion 2 / US-010 AC-1 (type from content, not extension or MIME): design keeps extension and MIME layers that only reject on disagreement with magic bytes. Probably compatible; human to confirm.
2d. NFR-001 `ci-matrix` with OS matrix as open question: design decides Linux-only CI initially (ADR-014); recorded as a decision against that open question.
2e. FR-005.1 / FR-003.1 / FR-006.2 (also FR-004.1, US-003 AC-1) vs response shape: FR-005.1 requires a Pydantic model for the FR-003.1 fields (eight keys incl. `path`); FR-006.2 requires returning FR-005 validated metadata. Design omits `path` and omits/nulls `created_at` in the API response (ADR-007, ADR-010, data-flow B.4) and leaves `name` open. Human decides: amend FR-005.1 or keep `path` internal-only.
2f. NFR-007 vs the "exactly five fields" log set: NFR-007 says logs SHALL carry correlation_id, tenant_id and job_id; ADR-012/CS-009 specify five fields, tenant_id/job_id only if the backend sends them. Human decides: amend NFR-007 or add the two fields.
2g. NFR-003 criterion 3, NFR-009 criterion 5, US-009 AC-4 vs deferred CI: CI workflow (ruff, pyright, pytest; image build; block merge). ADR-014 defers remote CI until a GitHub remote exists (none today); its step list has no image build or container smoke test and no required-checks setup. Same family as 2d. Human decides: accept deferral, create the remote, or amend.
2h. FR-002.1 AC-2 / US-002 AC-2: `status == "running"`; CS-002 proposes status from readiness (NFR-006 criterion 3). The two requirements conflict. Human decides which wins.
2i. FR-003.2 AC-4, FR-003 description ("does not read content"), FR-003.3, US-004 AC-3, US-003 AC-4: CS-003 step 5' makes `extract_metadata` (API variant) derive `is_supported`/`mime_type` from magic bytes; the as-built core stays extension/name-based (text `x.pdf` is True). Human decides: keep that split, or amend FR-003.2/.3 so the core reads content too.
2j. FR-005.1 AC-2: types `str`/`int`/`bool`/`str | None`, non-ISO timestamp rejected; CS-005 uses `datetime`; serialised form (`+00:00` vs `Z`) undecided.
2k. FR-005.2 AC-1/AC-2, US-006: `Document` model deferred (CS-005, FUTURE). Accept deferral or pull in.
2l. FR-006.4 AC-1, US-007 AC-4: "all endpoints" in OpenAPI; OPEN whether `/health/*` is in the published snapshot and whether `/docs` is on in production (design docs now agree it is undecided).
2m. FR-004.1 AC-2: `json.dumps(indent=2)`. Design: CLI output stays byte-compatible; how it is produced internally is open (the `model_dump_json` claim was removed).
2n. NFR-006 criterion 5 / statement: timeouts, retries, idempotency deferred; request timeouts unset; no SLA.
2o. NFR-007 criterion 3 / statement: OpenTelemetry deferred (FUTURE).
2p. NFR-003 criterion 4: security-architecture section 8 minimum tests; ADR-014 covers only malformed-file and leak tests (no authn/tenant layer exists). Partial, rest deferred.
2q. NFR-001 criteria 2, 4, 5: pinning policy, tests on a Linux container image (design: runner only), `.vscode` system Python: none addressed by a CS/ADR.
2r. NFR-008 criteria 3, 6: pyproject description placeholder unaddressed; extension set literal in CS-003 vs CS-008 `allowed_types` (type names) vs hard-coded allow-lists in ADR-009/CS-010; whether the setting exists is open (partial).
2s. NFR-005 criteria 1-5 / US-011 AC-1, AC-2: NOT MET until a human moves the resume PDF; `tests/fixtures/*.pdf` exception vs "no PDF in wheel and sdist" (sdist contents UNVERIFIED); retention and no-training rules not designed.
2t. Wording only: ErrorEnvelope/"envelope" becomes ProblemDetails, `message` becomes `title`/`detail`, "accept a document" becomes multipart (NFR-004 criterion 6 met by never accepting paths), requirement-text ADR numbers are ENT-ADR; fallback version string `0.0.0+unknown` is a proposal with value/behaviour open (ADR-011, CS-002). Decisions against open questions: ruff E,F,I,UP,B and pyright standard, 80% coverage, 20 MiB cap, Linux-only CI, readiness meaning, error-code taxonomy.
2u. Design-internal: no `code` in the closed set for 404/405 (`StarletteHTTPException`) or the 503 not-ready response (CS-006, CS-007, ADR-008, CS-005). Human decides: add codes (public contract) or define a mapping.
2v. Design-internal: CS-010 `StoredUpload` is opaque (no path) but CS-003 `extract_metadata(path: Path)` needs a path; in-process hand-off undecided.
2w. Design-internal: CS-008 `allowed_types` setting vs hard-coded allow-lists (see 2r).
2x. User-directed layer decision: `schemas` is a pure-Pydantic leaf importable by core, CLI and api (core never imports `api/*`, fastapi or starlette); only `api/app.py` may import `TempDirUploadStore`. CLI byte-compatibility (2m) unaffected. No frontmatter change.
3. ADR file-name slugs for ADR-006, 008, 009, 010, 012, 014 no longer match the revised titles (kept deliberately so references stay valid).
4. CS-005 satisfies NFR-002 and NFR-008 but has no ADR carrying NFR-002 except ADR-014 (consistent; noted only).
