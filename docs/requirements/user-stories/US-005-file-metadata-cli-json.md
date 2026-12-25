---
id: "US-005"
title: "Print file metadata as JSON from the command line"
type: "user-story"
priority: "P0"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Developer/integrator using the CLI or library"
implements_fr: ["FR-004"]
implements_nfr: ["NFR-006"]
test_files: []
epic: "file-metadata"
implementation_status: "implemented"
---

# US-005: Print file metadata as JSON from the command line

## Story
As a **developer/integrator**, I want **to run `python -m document_intelligence_ai.file_metadata <file>`**, so that **I can inspect a file's metadata as JSON and script around the exit code**.

## Acceptance Criteria
- [ ] AC-1: Given a regular file, when I run the CLI, then indented JSON of the metadata is written to stdout and exit code is 0.
- [ ] AC-2: Given a missing file, a directory or an unreadable file, when I run the CLI, then `<prog>: <error>` is written to stderr and exit code is 1.
- [ ] AC-3: Given no path argument, when I run the CLI, then argparse prints usage and exit code is 2.
- [ ] AC-4: Given `--help`, when I run the CLI, then usage is shown and exit code is 0.
- [ ] AC-5: Given the package is installed, then there is no console-script alias for this CLI (invoked via `-m` only).

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1 | (none yet) | Subprocess on a `tmp_path` file; parse stdout JSON |
| AC-2 | (none yet) | Subprocess on missing path; assert exit 1 and stderr |
| AC-3, AC-4 | (none yet) | Assert exit 2 and exit 0 |
