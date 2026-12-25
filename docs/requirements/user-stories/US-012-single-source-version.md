---
id: "US-012"
title: "Report the package version from a single source"
type: "user-story"
priority: "P2"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Platform operator"
implements_fr: ["FR-002"]
implements_nfr: ["NFR-008"]
test_files: []
epic: "operations"
implementation_status: "partial"
---

# US-012: Report the package version from a single source

## Story
As a **platform operator**, I want **the reported version to always equal the packaged version**, so that **I can trust which release is running**.

## Acceptance Criteria
- [ ] AC-1: Given `pyproject.toml` version "0.1.0", when I call `get_service_info()`, then `version` is "0.1.0" (met today by duplication).
- [ ] AC-2: Given the version is bumped in `pyproject.toml` only, when I call `get_service_info()`, then the new version is reported (not met: hardcoded in `main.py`; target `importlib.metadata`).

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1, AC-2 | (none yet) | Compare `get_service_info()["version"]` with `importlib.metadata.version("document-intelligence-ai")` |
