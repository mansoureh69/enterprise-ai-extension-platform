---
name: eng-security-review
description: Security review for this repository's engineering workflow, in two modes - threat model (design, before GATE 2) and code review (implementation, before GATE 4). Covers trust boundaries, authN/authZ, input validation, file upload security, dependencies, privacy and logging. Read-only; produces a security assessment report.
argument-hint: "<task-id> threat-model|code"
---

# Security review

## Purpose
Give the human an independent, evidence-based security assessment at GATE 2 (design) and GATE 4 (implementation).

## Required inputs
- Mode: `threat-model` or `code`.
- Task artifacts: requirements, ADRs/specs (threat model) or the change set (code).
- `enterprise-ai-architecture-docs/docs/security/security-architecture.md`, NFR-004/005/007, ADR-008/009/010/012/013.

## Execution steps
Threat-model mode:
1. Draw the data flow in text: actors, processes, stores, trust boundaries.
2. Apply STRIDE per element crossing a boundary.
3. For each threat: existing or proposed control, residual risk, severity.
4. List security requirements the design must state (validation points, limits, logging rules).

Code mode:
1. Enumerate entry points and untrusted inputs in the change set.
2. Trace each input to its sinks (filesystem, logs, responses, subprocess, LLM prompts).
3. Check validation, size limits during streaming, path handling, temp file permissions and cleanup, error and log content, secrets handling.
4. Review `pyproject.toml`/`uv.lock` for new or risky dependencies; mark unverifiable versions `UNVERIFIED` (no scanner installed; do not install one).
5. Confirm nothing personal ships: wheel/image must not include `src/document_intelligence_ai/docs/` (check by file listing only; never open those files).

## Expected outputs
Security assessment report (returned to the orchestrator, saved as `docs/engineering/reports/<task-id>/security-<mode>.md`): scope, threat table or entry-point table, findings `SEC-nnn` (severity, evidence, scenario, fix, owner), unverified items, verdict.

## Acceptance criteria
- Every trust boundary and untrusted input in scope is listed and assessed.
- Every finding has file:line or document evidence and a concrete scenario.
- No critical/high finding left without an owner.

## Failure conditions
- Artifacts not available or out of date versus `gate.py status`.
- A finding needs a fix to proceed: report it; never modify files.
- Critical finding: mark the gate as blocked in the verdict.
