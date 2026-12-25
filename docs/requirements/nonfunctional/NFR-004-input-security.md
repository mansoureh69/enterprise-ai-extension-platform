---
id: "NFR-004"
title: "Untrusted input handling and resource limits"
type: "nonfunctional"
category: "security"
focus_track: "security"
priority: "P0"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["src/document_intelligence_ai/file_metadata.py", "enterprise-ai-architecture-docs/docs/technology-constitution.md", "enterprise-ai-architecture-docs/docs/security/security-architecture.md"]
test_files: []
verification_method: "test"
---

# NFR-004 Untrusted input handling and resource limits

**Focus track:** security (ISO/IEC 27001)
**Current status:** PARTIAL (gap) for implemented code; remainder TARGET-ONLY

## Requirement
Documents, OCR text and model outputs SHALL be treated as untrusted (constitution section 8; security-architecture sections 4-5). File type SHALL be validated from actual content, not extension or MIME guess, and size and page limits SHALL be enforced before processing.

## Measurable criteria
| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | Only regular files are accepted; directories, devices and FIFOs raise `ValueError` | met | `file_metadata.py` (`Not a regular file`) |
| 2 | `is_supported` derived from content (magic bytes), not just `.pdf`/`.png` extension | not met: extension-only, case-insensitive, hardcoded set | `file_metadata.py` |
| 3 | `mime_type` not trusted for decisions | partial: name-based `mimetypes.guess_type` only | `file_metadata.py` |
| 4 | Maximum file size enforced and rejected with explicit error | not met: no limit | `file_metadata.py` |
| 5 | Maximum page count enforced for PDFs | target-only (no content parsing yet) | security-architecture.md |
| 6 | Path handling: `Path.absolute()` does not resolve symlinks or `..`; stat follows symlinks. Accepting API-supplied paths requires explicit policy | partial | `file_metadata.py` |
| 7 | Model output validated against schemas before use | target-only (depends on FR-005) | constitution section 8 |

## Open questions
- Numeric maximum file size and page count: not given in the docs.
- Allowed file types beyond PDF/PNG?
