---
id: "ADR-015"
title: "Container image and environment-driven configuration"
type: "adr"
status: "proposed"
version: "1.1"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-009", "NFR-004", "NFR-001"]
satisfies_fr: ["FR-006"]
evidence: "inferred"
---

# ADR-015: Container image and environment-driven configuration

## Status
PROPOSED (re-confirmed 2026-12-20 per user direction: keep multi-stage image, non-root user, env config; health path updated). The human accepts or redirects it at the Design sign-off.

## Context
No Dockerfile exists (NFR-009, US-008). Limits such as the upload cap (ADR-009) and the temp directory and TTL (ADR-010) must be configurable without code changes, and secrets must never be baked in or logged. Related: ENT-ADR-014 (Docker baseline).

## Decision
We will ship a multi-stage `python:3.12-slim` Dockerfile (base image tag UNVERIFIED, not checked): the builder runs `uv sync --locked --no-dev`, the runtime copies the venv, runs as a NON-ROOT user with a uvicorn entrypoint and a HEALTHCHECK on `GET /health/live` (unversioned, ADR-006; NOT `/api/v1/health/live`). The container's private upload temp directory (ADR-010) is writable by that user only. Configuration comes from `DOCINTEL_*` environment variables, validated once at startup (fail fast); implementation is `pydantic-settings` or `os.environ` plus Pydantic (to be decided). `.dockerignore` excludes `local/`, `.venv`, tests and `*.pdf` outside fixtures (ADR-013). The Dockerfile itself is written in Develop (FUTURE).

## Alternatives considered
- Single-stage image: simplest, but ships build tooling and a larger attack surface.
- Running as root: rejected; unnecessary privilege.
- Distroless or Alpine: smaller, but musl and missing shell complicate debugging and wheels (UNVERIFIED claim); deferred.
- Config file instead of env: more expressive, but env is the container norm and avoids mounted secrets files for now.

## Consequences
- Easier: reproducible, small, non-root image; the same lockfile as CI; probes independent of the API version.
- Accepted cost: image rebuild for every dependency update; `pydantic-settings` would be a new dependency; `uvicorn` and `python-multipart` must be added (DI-003, DI-004); a read-only root filesystem would require a mounted writable temp volume (not decided).
- Linked: FR-006, NFR-001, NFR-004, NFR-009, US-008. Related: ENT-ADR-014.

## Open questions for the human
1. UNRESOLVED: base image choice, image size and startup targets, registry.
2. UNRESOLVED: concrete non-root UID and whether the root filesystem is read-only.
3. UNRESOLVED: `pydantic-settings` vs `os.environ` plus Pydantic.
