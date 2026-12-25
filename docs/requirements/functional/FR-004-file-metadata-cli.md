---
id: "FR-004"
title: "File metadata command-line interface"
type: "functional"
priority: "P1"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["src/document_intelligence_ai/file_metadata.py"]
test_files: []
depends_on: ["FR-003"]
implements: ["US-005", "US-009"]
---

# FR-004: File metadata command-line interface

**Implementation status:** implemented (untested). Invoked via `python -m document_intelligence_ai.file_metadata`; no console-script entry.

## Description
An argparse CLI that prints the FR-003 metadata as JSON.

## Requirements

### FR-004.1: JSON output on success
The CLI SHALL accept one positional `file_path`, print `json.dumps(metadata, indent=2)` to stdout, and exit 0.

**Acceptance Criteria:**
- AC-1: For an existing file, stdout parses as JSON with the eight FR-003.1 keys; exit code 0.
- AC-2: Output is indented by 2 spaces.

### FR-004.2: Error reporting
On `OSError` or `ValueError` the CLI SHALL write `<prog>: <error>` to stderr, write nothing to stdout, and exit 1.

**Acceptance Criteria:**
- AC-1: A missing path exits 1, stderr starts with the program name, stdout is empty.
- AC-2: A directory path exits 1 with `Not a regular file` in stderr.

### FR-004.3: Usage and help
The CLI SHALL support `--help` (exit 0) and, when the argument is missing, print argparse usage and exit 2.

**Acceptance Criteria:**
- AC-1: `--help` exits 0 and mentions `file_path`.
- AC-2: No arguments exits 2 with usage on stderr.

## Traceability
| Sub-req | Test file | Source reference |
|---------|-----------|-----------------|
| FR-004.1 | none (gap) | file_metadata.py:45-55 |
| FR-004.2 | none (gap) | file_metadata.py:50-53 |
| FR-004.3 | none (gap) | file_metadata.py:46-48 |
