# Requirements index

Project: document-intelligence-ai 0.1.0. No tests exist yet, so every test reference is a gap or planned. See [traceability-matrix.md](traceability-matrix.md) and [review-checklist.md](review-checklist.md).

## Functional requirements

| ID | Title | Priority | Status | Implementation | Link |
|----|-------|----------|--------|----------------|------|
| FR-001 | Console script entry point | P2 | review | implemented (placeholder, untested) | [file](functional/FR-001-console-entry.md) |
| FR-002 | Service info report | P1 | review | implemented (untested) | [file](functional/FR-002-service-info.md) |
| FR-003 | Extract metadata for a local file | P0 | review | implemented (untested) | [file](functional/FR-003-file-metadata-extraction.md) |
| FR-004 | File metadata command-line interface | P1 | review | implemented (untested) | [file](functional/FR-004-file-metadata-cli.md) |
| FR-005 | Validated document and metadata schemas | P1 | draft | planned (week 2) | [file](functional/FR-005-document-schemas.md) |
| FR-006 | Document API under /api/v1 | P1 | draft | planned (week 3) | [file](functional/FR-006-document-api.md) |

## Non-functional requirements

| ID | Title | Priority | Status | Implementation | Link |
|----|-------|----------|--------|----------------|------|
| NFR-001 | Runtime platform and reproducible installs | P1 | review | partial | [file](nonfunctional/NFR-001-runtime-platform.md) |
| NFR-002 | Code quality: lint and type checking | P1 | review | partial | [file](nonfunctional/NFR-002-code-quality.md) |
| NFR-003 | Testability and automated verification | P0 | review | not met | [file](nonfunctional/NFR-003-testability.md) |
| NFR-004 | Untrusted input handling and resource limits | P0 | review | partial / target-only | [file](nonfunctional/NFR-004-input-security.md) |
| NFR-005 | Privacy and clean packaging | P0 | review | not met | [file](nonfunctional/NFR-005-privacy-packaging.md) |
| NFR-006 | Reliability and explicit errors | P1 | review | partial | [file](nonfunctional/NFR-006-reliability-errors.md) |
| NFR-007 | Observability and safe logging | P2 | review | target-only | [file](nonfunctional/NFR-007-observability.md) |
| NFR-008 | Maintainability and dependency rules | P2 | review | partial | [file](nonfunctional/NFR-008-maintainability.md) |
| NFR-009 | Packaging and deployment readiness | P2 | review | partial | [file](nonfunctional/NFR-009-packaging-deployment.md) |

## User stories

| ID | Title | Priority | Status | Implementation | Link |
|----|-------|----------|--------|----------------|------|
| US-001 | Run the installed console entry point | P2 | review | implemented | [file](user-stories/US-001-run-console-entry-point.md) |
| US-002 | Get service info report | P1 | review | implemented | [file](user-stories/US-002-get-service-info.md) |
| US-003 | Extract metadata for a local file | P0 | review | implemented | [file](user-stories/US-003-extract-file-metadata.md) |
| US-004 | Screen files by supported type | P1 | review | partial | [file](user-stories/US-004-screen-supported-file-types.md) |
| US-005 | Print file metadata as JSON from the command line | P0 | review | implemented | [file](user-stories/US-005-file-metadata-cli-json.md) |
| US-006 | Use validated document and metadata schemas | P1 | review | planned | [file](user-stories/US-006-validated-document-schemas.md) |
| US-007 | Enterprise backend calls the document API | P1 | review | planned | [file](user-stories/US-007-backend-calls-document-api.md) |
| US-008 | Deploy and monitor the service | P1 | review | planned | [file](user-stories/US-008-operate-and-deploy-service.md) |
| US-009 | Enforce the quality gate for tests, lint and types | P0 | review | partial | [file](user-stories/US-009-quality-gate-tests-lint-types.md) |
| US-010 | Treat documents as untrusted input | P0 | review | planned | [file](user-stories/US-010-untrusted-input-validation.md) |
| US-011 | Keep personal data out of the repo and built artifacts | P0 | review | not met | [file](user-stories/US-011-no-personal-data-in-artifacts.md) |
| US-012 | Report the package version from a single source | P2 | review | partial | [file](user-stories/US-012-single-source-version.md) |

## Consolidated open questions

- Maximum file size and page count (NFR-004).
- Latency and availability SLA, throughput (NFR-006).
- Test coverage threshold (NFR-003).
- Retention periods for documents and results.
- ruff and pyright strictness and committed configuration (NFR-002).
- Dependency pinning policy (NFR-001, NFR-008).
- Log retention and SLOs (NFR-007).
- Docker image size and startup time targets (NFR-009).
- FR-005.3: policy for unknown fields (reject or ignore).
- FR-006: upload request shape (multipart vs path/reference) and readiness response (200 vs 503 semantics).
