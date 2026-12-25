---
id: "FR-003"
title: "Extract metadata for a local file"
type: "functional"
priority: "P0"
status: "review"
version: "1.0"
created: "2026-12-19"
author: "requirement-author-agent"
reviewer: "requirement-reviewer-agent"
source_files: ["src/document_intelligence_ai/file_metadata.py"]
test_files: []
depends_on: []
implements: ["US-003", "US-004", "US-009", "US-010"]
---

# FR-003: Extract metadata for a local file

**Implementation status:** implemented (untested). Limits: extension-only support check and name-based MIME (see NFR-004).

## Description
`get_file_metadata(file_path: str | Path)` returns a dict of filesystem metadata for a regular file. It does not read file content.

## Requirements

### FR-003.1: Returned keys
The function SHALL return exactly the keys `name`, `path`, `extension`, `size_bytes`, `is_supported`, `mime_type`, `created_at`, `modified_at`.

**Acceptance Criteria:**
- AC-1: For an existing regular file the key set equals the eight names above.
- AC-2: `name` is the final path component; `path` is the absolute path (`Path.absolute()`, symlinks and `..` not resolved).
- AC-3: `size_bytes` is an `int` equal to the file's size.

### FR-003.2: Extension and support flag
`extension` SHALL be the last suffix with original case ("" if none). `is_supported` SHALL be true only when the lowercased extension is `.pdf` or `.png`, judged by extension alone.

**Acceptance Criteria:**
- AC-1: `a.pdf` and `a.png` give `is_supported == True`; `A.PDF` gives `True` and `extension == ".PDF"`.
- AC-2: `a.txt` and a file with no extension give `False` (extension `""`).
- AC-3: `a.tar.gz` has extension `.gz`.
- AC-4: A text file named `x.pdf` gives `True` (no content check).

### FR-003.3: MIME type
`mime_type` SHALL come from `mimetypes.guess_type` on the file name, or `None` when unknown.

**Acceptance Criteria:**
- AC-1: `a.pdf` gives `application/pdf`; `a.png` gives `image/png`.
- AC-2: A file with an unknown extension gives `None`.

### FR-003.4: Timestamps
`modified_at` SHALL be the UTC ISO-8601 string of `st_mtime`. `created_at` SHALL be the UTC ISO-8601 string of the birth time where the platform provides `st_birthtime` (Windows, macOS on Python 3.12+), otherwise `None` (e.g. Linux).

**Acceptance Criteria:**
- AC-1: `modified_at` parses with `datetime.fromisoformat` and has zero UTC offset.
- AC-2: `created_at` is `None` or a UTC ISO-8601 string; on Windows and macOS it is a string.

### FR-003.5: Error behavior
The function SHALL raise `ValueError("Not a regular file: <path>")` for non-regular files (e.g. directories; file_metadata.py:13-15). It SHALL let `FileNotFoundError`, `PermissionError` and other `OSError` from `stat()` propagate unwrapped. Symlinks are followed.

**Acceptance Criteria:**
- AC-1: A directory path raises `ValueError` whose message starts with `Not a regular file:`.
- AC-2: A missing path raises `FileNotFoundError`.
- AC-3: A symlink to a regular file returns that file's metadata.

### FR-003.6: Size validation
The function SHALL raise `ValueError` when `st_size` is not a non-negative `int`. The message starts with `File size must be a non-negative integer` (file_metadata.py:17-19).

**Acceptance Criteria:**
- AC-1: Given a monkeypatched `stat` result with a negative `st_size`, when `get_file_metadata` is called, then it raises `ValueError` whose message starts with `File size must be`.
- AC-2: Given a monkeypatched `st_size` that is not an `int` (e.g. a float), when called, then it raises the same `ValueError`.

## Traceability
| Sub-req | Test file | Source reference |
|---------|-----------|-----------------|
| FR-003.1 | none (gap) | src/document_intelligence_ai/file_metadata.py:10-42 |
| FR-003.2 | none (gap) | file_metadata.py:21-22 |
| FR-003.3 | none (gap) | file_metadata.py:23 |
| FR-003.4 | none (gap) | file_metadata.py:24-41 |
| FR-003.5 | none (gap) | file_metadata.py:13-15 |
| FR-003.6 | none (gap) | file_metadata.py:17-19 |
