---
id: "US-010"
title: "Treat documents as untrusted input"
type: "user-story"
priority: "P0"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Security/privacy reviewer"
implements_fr: ["FR-003", "FR-006"]
implements_nfr: ["NFR-004", "NFR-007"]
test_files: []
epic: "security-privacy"
implementation_status: "planned"
---

# US-010: Treat documents as untrusted input

PLANNED hardening. Current behavior: extension-only `is_supported`, name-based MIME, no size limit, no content read.

## Story
As a **security/privacy reviewer**, I want **file type, size and page limits enforced on actual content**, so that **malicious or oversized documents cannot bypass checks by renaming or crafting files**.

## Acceptance Criteria
- [ ] AC-1: Given a file whose extension says `.pdf` or `.png` but whose content is another type, when validated, then it is rejected as unsupported.
- [ ] AC-2: Given a file above the configured size limit, when validated, then it is rejected with an explicit error before processing.
- [ ] AC-3: Given a PDF above the configured page limit, when validated, then it is rejected with an explicit error.
- [ ] AC-4: Given a rejection or failure, when logged or returned, then the log and error contain no raw document content or secrets.
- [ ] AC-5: Given the API, then limits are configurable and documented (limit values are an open question).

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1 to AC-3 | (planned) | Fake-extension, oversized and many-page fixtures |
| AC-4 | (planned) | Log and error secret-leak check |
