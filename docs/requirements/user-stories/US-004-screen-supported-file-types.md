---
id: "US-004"
title: "Screen files by supported type"
type: "user-story"
priority: "P1"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Developer/integrator using the CLI or library"
implements_fr: ["FR-003"]
implements_nfr: ["NFR-004"]
test_files: []
epic: "file-metadata"
implementation_status: "partial"
---

# US-004: Screen files by supported type

## Story
As a **developer/integrator**, I want **`is_supported` to tell me whether a file is a PDF or PNG**, so that **my pipeline can skip unsupported documents early**.

## Acceptance Criteria
- [ ] AC-1: Given a file ending `.pdf` or `.png` in any letter case, when metadata is read, then `is_supported` is true.
- [ ] AC-2: Given any other or missing extension, when metadata is read, then `is_supported` is false.
- [ ] AC-3: Given a file renamed to `.pdf` whose content is not a PDF, when metadata is read, then `is_supported` is currently true (known gap: extension only, no content check, no size limit; target is content-based validation, see US-010).

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1 | (none yet) | Parametrize `.pdf`, `.PDF`, `.png`, `.PNG` |
| AC-2 | (none yet) | `.txt`, no extension |
| AC-3 | (none yet) | Characterization test documenting the gap |
