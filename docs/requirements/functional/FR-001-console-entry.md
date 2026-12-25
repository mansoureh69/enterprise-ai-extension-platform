---
id: "FR-001"
title: "Console script entry point"
type: "functional"
priority: "P2"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["src/document_intelligence_ai/__init__.py", "pyproject.toml"]
test_files: []
depends_on: []
implements: ["US-001", "US-009"]
---

# FR-001: Console script entry point

**Implementation status:** implemented (placeholder, untested; no test files exist)

## Description
The package exposes a console script `document-intelligence-ai` whose target is `document_intelligence_ai:main`. Today it is a placeholder that prints a greeting.

## Requirements

### FR-001.1: Console script prints greeting
The `main()` function in `__init__.py` SHALL print `Hello from document-intelligence-ai!` to stdout, take no arguments, and return `None`.

**Acceptance Criteria:**
- AC-1: Calling `document_intelligence_ai.main()` writes exactly `Hello from document-intelligence-ai!\n` to stdout and returns `None`.
- AC-2: `uv run document-intelligence-ai` exits 0 and prints that line.

### FR-001.2: Script registration
`pyproject.toml` `[project.scripts]` SHALL map `document-intelligence-ai` to `document_intelligence_ai:main`.

**Acceptance Criteria:**
- AC-1: After `uv sync`, the `document-intelligence-ai` command is resolvable in the project environment.

## Traceability
| Sub-req | Test file | Source reference |
|---------|-----------|-----------------|
| FR-001.1 | none (gap) | src/document_intelligence_ai/__init__.py:1-2 |
| FR-001.2 | none (gap) | pyproject.toml [project.scripts] |
