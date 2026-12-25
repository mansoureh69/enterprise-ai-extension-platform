---
id: "US-008"
title: "Deploy and monitor the service"
type: "user-story"
priority: "P1"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Platform operator"
implements_fr: ["FR-006", "FR-002"]
implements_nfr: ["NFR-001", "NFR-007", "NFR-009"]
test_files: []
epic: "operations"
implementation_status: "planned"
---

# US-008: Deploy and monitor the service

PLANNED. Today only a wheel/sdist build and a console script exist; no Dockerfile, health endpoints, logging or CI.

## Story
As a **platform operator**, I want **a containerized service with health and readiness endpoints, externalized config and structured logs**, so that **I can deploy, probe and troubleshoot it**.

## Acceptance Criteria
- [ ] AC-1: Given the repo, when I run `uv build`, then a wheel and sdist are produced (met today).
- [ ] AC-2: Given the Docker image on Linux with Python 3.12, when started, then the service answers the health and readiness endpoints with 200.
- [ ] AC-3: Given invalid or missing required configuration, when the service starts, then it fails fast with an explicit error.
- [ ] AC-4: Given a request, when logs are emitted, then they are structured, carry a correlation id, and contain no secrets or raw document content.
- [ ] AC-5: Given `uv.lock`, when I run `uv sync`, then installs are reproducible.

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1, AC-5 | (none yet) | CI build and sync step |
| AC-2, AC-3 | (planned) | Container smoke test and config validation test |
| AC-4 | (planned) | Log capture test with secret-leak check |
