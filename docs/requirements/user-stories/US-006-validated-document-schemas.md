---
id: "US-006"
title: "Use validated document and metadata schemas"
type: "user-story"
priority: "P1"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Developer/integrator using the CLI or library"
implements_fr: ["FR-005"]
implements_nfr: ["NFR-006", "NFR-008"]
test_files: []
epic: "api-contract"
implementation_status: "planned"
---

# US-006: Use validated document and metadata schemas

PLANNED (roadmap week 2). Not implemented; `pydantic` is declared but unused.

## Story
As a **developer/integrator**, I want **Pydantic models for document and file metadata**, so that **payloads are validated at the boundary and a JSON schema can be published**.

## Acceptance Criteria
- [ ] AC-1: Given a valid metadata payload, when parsed into the model, then it validates and round-trips to the same JSON.
- [ ] AC-2: Given an invalid payload (wrong type, missing field), when parsed, then a validation error identifies the field.
- [ ] AC-3: Given the models, when I request the JSON schema, then it is produced without error.
- [ ] AC-4: Given the models, then the domain layer imports no web framework or LLM provider.

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1 to AC-3 | (planned) | Valid/invalid payload tests and schema output |
| AC-4 | (planned) | Import-boundary check |
