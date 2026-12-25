---
id: "FR-002"
title: "Service info report"
type: "functional"
priority: "P1"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["src/document_intelligence_ai/main.py"]
test_files: []
depends_on: []
implements: ["US-002", "US-008", "US-009", "US-012"]
---

# FR-002: Service info report

**Implementation status:** implemented (untested). Not an HTTP endpoint; see FR-006 for the planned API.

## Description
`get_service_info()` returns a dict describing the service. `status` is a constant, not a real health check.

## Requirements

### FR-002.1: Service info fields
`get_service_info()` SHALL return a `dict[str, str]` with exactly the keys `service`, `version`, `status`, `timestamp`.

**Acceptance Criteria:**
- AC-1: The key set equals `{"service","version","status","timestamp"}`.
- AC-2: `service == "Document Intelligence"`, `version == "0.1.0"`, `status == "running"`.
- Known gap: `status` is a constant, not a real health check (NFR-006 criterion 3).

### FR-002.2: UTC timestamp
`timestamp` SHALL be the current time as a UTC ISO-8601 string.

**Acceptance Criteria:**
- AC-1: `datetime.fromisoformat(timestamp)` parses and its UTC offset is zero (string ends with `+00:00`).
- AC-2: The parsed value lies between times captured before and after the call.

### FR-002.3: Module execution output
Running `python -m document_intelligence_ai.main` SHOULD print the dict (Python repr, not JSON) and exit 0.

**Acceptance Criteria:**
- AC-1: Command exits 0 and stdout is the repr of a dict containing the four keys.

### FR-002.4: Version consistency (known gap)
`version` SHOULD equal the package version in `pyproject.toml`. Currently it is hardcoded and duplicated (see NFR-008).

**Acceptance Criteria:**
- AC-1: `get_service_info()["version"]` equals the version declared in `pyproject.toml` (holds today only by coincidence).

## Traceability
| Sub-req | Test file | Source reference |
|---------|-----------|-----------------|
| FR-002.1 | none (gap) | src/document_intelligence_ai/main.py:4-11 |
| FR-002.2 | none (gap) | src/document_intelligence_ai/main.py:10 |
| FR-002.3 | none (gap) | src/document_intelligence_ai/main.py:14-15 |
| FR-002.4 | none (gap) | src/document_intelligence_ai/main.py:8 |
