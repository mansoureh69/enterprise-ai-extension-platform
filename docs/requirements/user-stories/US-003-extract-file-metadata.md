---
id: "US-003"
title: "Extract metadata for a local file"
type: "user-story"
priority: "P0"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
persona: "Developer/integrator using the CLI or library"
implements_fr: ["FR-003"]
implements_nfr: ["NFR-003", "NFR-006"]
test_files: []
epic: "file-metadata"
implementation_status: "implemented"
---

# US-003: Extract metadata for a local file

## Story
As a **developer/integrator**, I want **to call `get_file_metadata(path)` on a local file**, so that **I get name, path, extension, size, support flag, MIME type and timestamps without reading file content**.

## Acceptance Criteria
- [ ] AC-1: Given a regular `.pdf` or `.png` file, when I call `get_file_metadata`, then the result has keys `name`, `path`, `extension`, `size_bytes`, `is_supported`, `mime_type`, `created_at`, `modified_at`.
- [ ] AC-2: Given a relative path, when called, then `path` is absolute (no symlink or `..` resolution) and `name` is the file name.
- [ ] AC-3: Given a file, when called, then `size_bytes` is an int equal to the file size and `extension` keeps its original case ("" if none; last suffix only).
- [ ] AC-4: Given a file with a known extension, when called, then `mime_type` comes from the name; for an unknown extension it is `None`.
- [ ] AC-5: Given a file, when called, then `modified_at` is a UTC ISO-8601 string and `created_at` is a UTC ISO-8601 string where the platform provides a birth time (Windows, macOS) or `None` otherwise (Linux).
- [ ] AC-6: Given a directory, device or FIFO, when called, then `ValueError("Not a regular file: <path>")` is raised.
- [ ] AC-7: Given a missing or unreadable path, when called, then `FileNotFoundError`, `PermissionError` or `OSError` propagates unwrapped.

## Test Coverage
| Criterion | Test file | Description |
|-----------|-----------|-------------|
| AC-1 to AC-5 | (none yet) | Use `tmp_path` fixtures for pdf/png/no-extension files |
| AC-6 | (none yet) | Pass `tmp_path` directory; expect ValueError |
| AC-7 | (none yet) | Pass missing path; expect FileNotFoundError |
