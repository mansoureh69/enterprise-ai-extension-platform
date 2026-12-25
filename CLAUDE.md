# CLAUDE.md
This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Python 3.12, managed with `uv` (src layout, `uv_build` backend). Run from the repo root.

```
uv sync                                                   # install deps (incl. dev group)
uv run document-intelligence-ai                           # console script (prints hello)
uv run python -m document_intelligence_ai.main            # service info dict
uv run python -m document_intelligence_ai.file_metadata <file>   # JSON metadata CLI (--help available)
uv run pytest                                             # all tests
uv run pytest path/to/test_x.py::test_name                # single test
uv run ruff check [--fix]                                 # lint
uv run ruff format                                        # format
uv run pyright                                            # type check
uv build                                                  # build wheel/sdist
```

Known state: no tests exist yet (`pytest` exits 5, "0 collected"); `ruff check` reports 3 auto-fixable errors (e.g. UP017, use `datetime.UTC` in `file_metadata.py`); pyright is clean. No ruff/pyright/pytest config in `pyproject.toml` (defaults). No CI.

## Current state (implemented)

Small package in `src/document_intelligence_ai/`:
- `__init__.py`: `main()` entry for the console script.
- `main.py`: `get_service_info()` returns service/version/status/UTC timestamp. Not a FastAPI app yet. Version `"0.1.0"` is hardcoded, duplicating `pyproject.toml`.
- `file_metadata.py`: `get_file_metadata(path)` returns name, path, extension, size_bytes, is_supported (`.pdf`/`.png`), mime_type, created_at, modified_at. Raises `ValueError` for non-regular files or invalid size. A separate argparse `main()` prints JSON and exits 1 on `OSError`/`ValueError`.

`fastapi` and `pydantic` are declared runtime deps but not imported yet. Dev deps: httpx (for FastAPI test client), pyright, pytest, ruff.

Conventions: full type hints, PEP 604 unions, stdlib first, UTC ISO-8601 timestamps, small pure functions with the CLI in a separate `main()` under a `__main__` guard.

## Target architecture (proposed, NOT implemented)

Source of truth: `enterprise-ai-architecture-docs/` (`technology-constitution.md`, `docs/architecture/*`, `docs/security/security-architecture.md`, `docs/decisions/ADR-001..015`, `docs/architecture/90-day-implementation-roadmap.md`). Status there is "Proposed baseline"; read the relevant ADR before designing against it.

- This repo becomes the independent Python 3.12 FastAPI + Pydantic AI execution service (ADR-003), behind an ASP.NET Core modular monolith that owns tenants, jobs, workflow, approvals and audit (ADR-002). The AI service must NOT mutate workflow state.
- Surrounding stack: Next.js frontend, PostgreSQL + pgvector (ADR-007), Docker (ADR-014), GitHub Actions, OpenAPI under `/api/v1` (ADR-011), OIDC + RBAC (ADR-012), OpenTelemetry (ADR-013), Azure and on-prem profiles (ADR-005), async jobs (ADR-008), LLM provider abstraction (ADR-009), human-in-the-loop (ADR-010), tenant isolation (ADR-006), connectors (ADR-004).
- Treat documents and model outputs as untrusted; never log secrets or raw document content.
- Roadmap: week 1 metadata processor (current), 2 Pydantic schemas, 3 FastAPI API + pytest, 4 LLM invoice extraction, 5 eval harness, 6 workflow/retries/idempotency, 7 provider adapters, 8 ASP.NET integration, then connectors, tenant security, observability, Azure, on-prem.
- Quality gate: a feature is not done without tests, validation, explicit errors, docs and measurable acceptance criteria.

## Gotchas

- `src/document_intelligence_ai/docs/` contains a personal resume PDF. Do not read, commit or publish it. It sits inside the package (would ship in the wheel) and is not gitignored; it should be moved out of the package.
- `docs/requirements/sdlc-metadata.yml` is SDLC state managed only by the `sdlc-state.mjs` script. Never hand-edit.
- `.vscode` points at the system Python, not the uv `.venv`.
- Repo has zero commits; local branch is `master`, main branch is `main`.
- Windows 11 host; Git Bash and PowerShell both available.

## AI engineering team (Claude Code)

The main session is the Engineering Orchestrator. For any feature or change, use skill `engineering-workflow`. Details: `docs/engineering/` (start with `README.md`).

- Agents (`.claude/agents/`): `software-architect`, `security-engineer` (read-only), `python-developer`, `qa-engineer` (tests only), `code-reviewer` (read-only). One level of delegation; subagents report to the orchestrator; the orchestrator writes reports to `docs/engineering/reports/<task-id>/`.
- Skills (`.claude/skills/`): engineering-workflow, requirements-analysis, architecture-design, design-review, eng-security-review, implementation, test-and-qa, eng-code-review, release-review. (`eng-` prefix avoids clashing with built-in `/code-review` and `/security-review`.)
- Gates G1 requirements, G2 architecture/ADRs, G3 technical design, G4 implementation, G5 release. Check with `python .claude/scripts/gate.py status`; request with `gate.py request G<n> --out ...`. Only the human approves, in their own terminal: `python .claude/scripts/gate.py approve G<n> --by "<name>"`. Approvals are SHA-256 bound; any change to an approved artifact makes the gate `stale` and downstream gates `blocked`.
- Never: commit, push, tag, publish, approve or revoke gates, edit `docs/engineering/gates/`, edit accepted ADRs or set an ADR to accepted, edit `enterprise-ai-architecture-docs/`. These are enforced by `.claude/settings.json` and hooks in `.claude/hooks/`; do not work around a denial, report it.
- Hooks: ruff format/fix after `.py` edits; quality gate (pytest, pyright, ruff on changed files) on Stop/SubagentStop when source changed; drift detection at session start and after edits.
- Existing Define sign-off in `sdlc-metadata.yml` is not hash-bound and does not count as G1 until the human records it with `gate.py approve G1`.
