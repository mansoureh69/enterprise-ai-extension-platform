---
id: "FR-005"
title: "Validated document and metadata schemas"
type: "functional"
priority: "P1"
status: "draft"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: []
test_files: []
depends_on: ["FR-003"]
implements: ["US-006", "US-007"]
---

# FR-005: Validated document and metadata schemas

**Implementation status:** planned (roadmap week 2). Not implemented: `pydantic` is declared but never imported. Nothing here describes current behavior.

## Description
Pydantic models that validate document and file-metadata payloads, replacing the untyped dict from FR-003.

## Requirements

### FR-005.1: File metadata model
The system SHALL provide a Pydantic model for the FR-003.1 fields with types `str`, `int`, `bool`, `str | None`.

**Acceptance Criteria:**
- AC-1: A valid payload validates and round-trips to JSON.
- AC-2: A negative `size_bytes` or a non-ISO timestamp is rejected with a `ValidationError`.

### FR-005.2: Document model
The system SHOULD provide a document model carrying the metadata plus identifier and supported type, with a generated JSON Schema.

**Acceptance Criteria:**
- AC-1: Valid and invalid payload tests exist and pass.
- AC-2: `model_json_schema()` output is produced and checked in tests.

### FR-005.3: Unknown fields
Models SHOULD reject unknown fields (`extra="forbid"`). Open question: confirm with the API contract in FR-006.

**Acceptance Criteria:**
- AC-1: A payload with an extra key raises `ValidationError`.

## Traceability
| Sub-req | Test file | Source reference |
|---------|-----------|-----------------|
| FR-005.1 | planned | none yet (roadmap week 2) |
| FR-005.2 | planned | none yet |
| FR-005.3 | planned | none yet |
