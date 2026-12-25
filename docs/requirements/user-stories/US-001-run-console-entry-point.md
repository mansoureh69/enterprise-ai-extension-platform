---
id: "US-001"
title: "Run the installed console entry point"
type: "user-story"
priority: "P2"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Developer/integrator using the CLI or library"
implements_fr: ["FR-001"]
implements_nfr: ["NFR-009"]
test_files: []
epic: "cli-and-library"
implementation_status: "implemented"
---

# US-001: Run the installed console entry point

## Story
As a **developer/integrator**, I want **to run `document-intelligence-ai` after installing the package**, so that **I can confirm the package installed and its console script is wired correctly**.

## Acceptance Criteria
- [ ] AC-1: Given the package is installed with `uv sync`, when I run `uv run document-intelligence-ai`, then it prints "Hello from document-intelligence-ai!" and exits 0.
- [ ] AC-2: Given the entry point is a placeholder, when it runs, then it takes no inputs and raises no errors.

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1 | (none yet) | Capture stdout of `main()` and assert the greeting |
| AC-2 | (none yet) | Call `main()` with no arguments; assert it returns None |
