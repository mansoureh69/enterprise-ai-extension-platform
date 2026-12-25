# Approval request: G3 Technical design approval

Generated: 2026-12-25T15:51:50.139511+00:00
Current state: not-approved
WARNING: prerequisite G2 is not-approved; approve it first.

## Artifacts and SHA-256 (CRLF-normalised)

| File | SHA-256 |
|---|---|
| `docs/design/component-specs/CS-001-console-entry-point.md` | `a7e540ea28441761…` |
| `docs/design/component-specs/CS-002-service-info-and-version.md` | `718ca788a0a326b3…` |
| `docs/design/component-specs/CS-003-file-metadata-core.md` | `7049b4dadc91c001…` |
| `docs/design/component-specs/CS-004-file-metadata-cli.md` | `325e0a14f712f63b…` |
| `docs/design/component-specs/CS-005-pydantic-schemas.md` | `9c138fcaf8a99d85…` |
| `docs/design/component-specs/CS-006-api-app-routes-health.md` | `ac8287335063969e…` |
| `docs/design/component-specs/CS-007-problem-details-and-correlation.md` | `9f2e9a926f0d90d9…` |
| `docs/design/component-specs/CS-008-config-settings.md` | `c8d8b9771f318e24…` |
| `docs/design/component-specs/CS-009-structured-logging.md` | `d965afadd09d056d…` |
| `docs/design/component-specs/CS-010-upload-handling-validation.md` | `d3d235c3236afb95…` |
| `docs/design/component-specs/CS-011-packaging-tooling-ci.md` | `fbeda59eff962fd3…` |
| `docs/design/dependency-interfaces/DI-001-fastapi.md` | `4e4f3f24445cc962…` |
| `docs/design/dependency-interfaces/DI-002-pydantic.md` | `0c95f50d16726e9d…` |
| `docs/design/dependency-interfaces/DI-003-uvicorn.md` | `89fd676fbdf2211a…` |
| `docs/design/dependency-interfaces/DI-004-python-multipart.md` | `a24abbb17e1ffbbc…` |
| `docs/design/dependency-interfaces/DI-005-stdlib-file-io.md` | `9ccf01551b0f712f…` |
| `docs/design/dependency-interfaces/DI-006-aspnet-openapi-contract.md` | `5d96771f7d64fd2f…` |
| `docs/design/design-traceability.md` | `9f8f85a1fb847bdc…` |

## To approve (human, in your own terminal)

```
python .claude/scripts/gate.py approve G3 --by "<your name>"
```
