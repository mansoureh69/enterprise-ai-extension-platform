---
id: "US-011"
title: "Keep personal data out of the repo and built artifacts"
type: "user-story"
priority: "P0"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Security/privacy reviewer"
implements_fr: []
implements_nfr: ["NFR-005", "NFR-009"]
test_files: []
epic: "security-privacy"
implementation_status: "not met"
---

# US-011: Keep personal data out of the repo and built artifacts

Current gap: a personal PDF sits inside the package directory, is not gitignored and would ship in the wheel and sdist. Its content must not be read or published.

## Story
As a **security/privacy reviewer**, I want **no personal or customer data in the repository or built packages**, so that **publishing the package cannot leak private documents**.

## Acceptance Criteria
- [ ] AC-1: Given the package source tree, when I list `src/document_intelligence_ai/`, then it contains no personal documents (PDFs) and the former location is gitignored.
- [ ] AC-2: Given `uv build`, when I list wheel and sdist contents, then no PDF or other personal file is present.
- [ ] AC-3: Given default configuration, then customer documents are not used for model training.
- [ ] AC-4: Given logs and errors, then secrets and raw document content are never emitted.

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1, AC-2 | (planned) | CI step: build and assert archive listing has no `.pdf` |
| AC-3, AC-4 | (planned) | Config default test; log leak check (see US-010) |
