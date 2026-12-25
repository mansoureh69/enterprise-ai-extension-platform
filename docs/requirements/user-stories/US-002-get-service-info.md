---
id: "US-002"
title: "Get service info report"
type: "user-story"
priority: "P1"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Platform operator"
implements_fr: ["FR-002"]
implements_nfr: ["NFR-008", "NFR-006"]
test_files: []
epic: "cli-and-library"
implementation_status: "implemented"
---

# US-002: Get service info report

## Story
As a **platform operator**, I want **a service info report with name, version, status and a UTC timestamp**, so that **I can identify which build is running and when the report was produced**.

## Acceptance Criteria
- [ ] AC-1: Given the package is importable, when I call `get_service_info()`, then it returns a dict with keys `service`, `version`, `status`, `timestamp`.
- [ ] AC-2: Given the current code, when I read the result, then `service` is "Document Intelligence", `version` is "0.1.0" and `status` is "running".
- [ ] AC-3: Given any call, when I read `timestamp`, then it is a UTC ISO-8601 string with a `+00:00` offset.
- [ ] AC-4: Given I run `python -m document_intelligence_ai.main`, when it completes, then the dict is printed as a Python repr (not JSON) and exit code is 0.
- [ ] AC-5: Given `status` is a constant, when documented, then it is not a real health check (known limitation; see US-008).

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1, AC-2 | (none yet) | Assert keys and values |
| AC-3 | (none yet) | Parse timestamp with `datetime.fromisoformat`; assert UTC offset |
| AC-4 | (none yet) | Run module via subprocess; assert exit 0 |
