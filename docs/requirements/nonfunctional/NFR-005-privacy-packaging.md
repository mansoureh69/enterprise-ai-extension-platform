---
id: "NFR-005"
title: "Privacy and clean packaging"
type: "nonfunctional"
category: "security"
focus_track: "security"
priority: "P0"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["src/document_intelligence_ai/docs/", ".gitignore", "pyproject.toml", "enterprise-ai-architecture-docs/docs/technology-constitution.md"]
test_files: []
verification_method: "code-review"
---

# NFR-005 Privacy and clean packaging

**Focus track:** security (ISO/IEC 27001; privacy)
**Current status:** NOT MET

## Requirement
No personal or customer data SHALL exist in the repository or in built artifacts (wheel/sdist). Customer data SHALL not be used for model training by default (constitution section 6). Prompts, secrets and other tenants' data SHALL never be exposed (constitution section 8).

## Measurable criteria
| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | `src/document_intelligence_ai/docs/` holds a personal PDF inside the package: it would ship in the wheel and is not gitignored | not met (file content deliberately not inspected) | CLAUDE.md gotchas, `.gitignore` |
| 2 | After `uv build`, listing wheel and sdist contents shows no PDF or personal data | not met until item 1 is fixed | verify with `uv build` and archive listing |
| 3 | `.gitignore` covers any local document/sample data directories | not met | `.gitignore` |
| 4 | Training on customer data off by default | target-only | constitution section 6 |
| 5 | Retention and deletion rules for customer documents defined | target-only | constitution section 6 |

## Required remediation (priority 1)
Move the PDF out of the package, add an ignore rule, and ensure it is not committed (repo has zero commits, so history is still clean).

## Open questions
- Retention periods for customer documents: not given in the docs.
