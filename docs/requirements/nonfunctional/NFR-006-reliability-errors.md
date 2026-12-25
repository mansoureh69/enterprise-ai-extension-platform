---
id: "NFR-006"
title: "Reliability and explicit errors"
type: "nonfunctional"
category: "reliability"
focus_track: "quality"
priority: "P1"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["src/document_intelligence_ai/file_metadata.py", "src/document_intelligence_ai/main.py", "enterprise-ai-architecture-docs/docs/architecture/system-architecture-specification.md", "enterprise-ai-architecture-docs/docs/technology-constitution.md"]
test_files: []
verification_method: "test"
---

# NFR-006 Reliability and explicit errors

**Focus track:** quality (ISO/IEC 25010 reliability)
**Current status:** PARTIAL

## Requirement
Failures SHALL be explicit, typed and distinguishable. The CLI SHALL use distinct exit codes; the planned API SHALL return a stable error envelope with error codes and correlation IDs (constitution section 5). Long-running processing SHALL use timeouts, retries with backoff and idempotency (system-architecture section 9).

## Measurable criteria
| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | Non-regular file and invalid (negative or non-int) `st_size` raise `ValueError`; missing/permission errors propagate as `OSError` subclasses | met (untested) | `file_metadata.py` |
| 2 | CLI exit codes: 0 success, 1 on `OSError`/`ValueError` (message on stderr), 2 on usage error | met (untested) | `file_metadata.py` main |
| 3 | `status` in service info reflects a real health check | not met: constant `"running"` | `main.py` |
| 4 | API errors use one documented envelope (code, message, correlation_id) | target-only (FR-006) | constitution section 5 |
| 5 | Timeouts, retry/backoff, idempotency for jobs | target-only (roadmap week 6) | system-architecture section 9 |

## Open questions
- No numeric availability, latency or throughput SLA exists in the docs. Targets are needed before performance can be verified.
- Final error code taxonomy and HTTP status mapping.
