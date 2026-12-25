# Traceability matrix

Tests: no test files exist. "gap (no tests)" = implemented but untested; "planned" = feature not implemented yet.

## US to FR to NFR to source to tests

| US | FR | NFR | Source files | Tests |
|----|----|-----|--------------|-------|
| US-001 | FR-001 | NFR-009 | src/document_intelligence_ai/__init__.py, pyproject.toml | gap (no tests) |
| US-002 | FR-002 | NFR-008, NFR-006 | src/document_intelligence_ai/main.py | gap (no tests) |
| US-003 | FR-003 | NFR-003, NFR-006 | src/document_intelligence_ai/file_metadata.py | gap (no tests) |
| US-004 | FR-003 | NFR-004 | src/document_intelligence_ai/file_metadata.py | gap (no tests) |
| US-005 | FR-004 | NFR-006 | src/document_intelligence_ai/file_metadata.py | gap (no tests) |
| US-006 | FR-005 | NFR-006, NFR-008 | none (planned) | planned |
| US-007 | FR-006, FR-005 | NFR-006, NFR-004 | none (planned) | planned |
| US-008 | FR-006, FR-002 | NFR-001, NFR-007, NFR-009 | src/document_intelligence_ai/main.py (FR-002 only) | planned (FR-006), gap (no tests) (FR-002) |
| US-009 | FR-001, FR-002, FR-003, FR-004 | NFR-001, NFR-002, NFR-003 | all package modules | gap (no tests) |
| US-010 | FR-003, FR-006 | NFR-004, NFR-007 | src/document_intelligence_ai/file_metadata.py (FR-003 only) | planned |
| US-011 | none | NFR-005, NFR-009 | none (packaging/repo hygiene) | planned |
| US-012 | FR-002 | NFR-008 | src/document_intelligence_ai/main.py, pyproject.toml | gap (no tests) |

## FR to US (reverse view)

| FR | Implemented by US | Source files | Tests |
|----|-------------------|--------------|-------|
| FR-001 | US-001, US-009 | __init__.py, pyproject.toml | gap (no tests) |
| FR-002 | US-002, US-008, US-009, US-012 | main.py | gap (no tests) |
| FR-003 | US-003, US-004, US-009, US-010 | file_metadata.py | gap (no tests) |
| FR-004 | US-005, US-009 | file_metadata.py | gap (no tests) |
| FR-005 | US-006, US-007 | none (planned) | planned |
| FR-006 | US-007, US-008, US-010 | none (planned) | planned |
