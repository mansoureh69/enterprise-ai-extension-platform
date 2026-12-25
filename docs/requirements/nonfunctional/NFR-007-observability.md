---
id: "NFR-007"
title: "Observability and safe logging"
type: "nonfunctional"
category: "quality"
focus_track: "quality"
priority: "P2"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["enterprise-ai-architecture-docs/docs/technology-constitution.md", "enterprise-ai-architecture-docs/docs/architecture/system-architecture-specification.md", "enterprise-ai-architecture-docs/docs/security/security-architecture.md"]
test_files: []
verification_method: "test"
---

# NFR-007 Observability and safe logging

**Focus track:** quality (ISO/IEC 25010 reliability/analysability); includes a security constraint on log content
**Current status:** TARGET-ONLY (nothing implemented; no logging in code)

## Requirement
The service SHALL emit structured logs carrying `correlation_id`, `tenant_id` and `job_id` (system-architecture section 10; ADR-013 OpenTelemetry). Logs and errors SHALL never contain secrets, tokens, full documents or unrestricted prompts (security-architecture section 7; CLAUDE.md).

## Measurable criteria
| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | Logs are structured (JSON) with a correlation ID on every request | target-only | constitution section 9 |
| 2 | Automated test injects a secret and a document body and asserts neither appears in logs or error responses | target-only | security-architecture section 7 |
| 3 | Traces/metrics via OpenTelemetry | target-only (post roadmap week 3) | ADR-013 |

## Open questions
- Log retention, sampling and metric SLO targets: not given in the docs.
