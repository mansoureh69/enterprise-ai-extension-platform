# document-intelligence-ai

Python AI execution service for document metadata, built with FastAPI and Pydantic v2. It is the Python service behind the enterprise ASP.NET Core backend: it receives a document, validates it, returns metadata, and keeps no state. Workflow, tenants, jobs and audit stay in the backend.

## Setup

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```sh
uv sync
```

## Run the API

```sh
uv run uvicorn document_intelligence_ai.api.app:create_app --factory --port 8000 --no-access-log
```

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/documents/metadata` | Multipart upload, field `file` (PDF or PNG). Returns name, extension, size, type and timestamps. |
| GET | `/health/live` | Liveness: always 200 while the process runs. |
| GET | `/health/ready` | Readiness: 200 once started with valid settings, else 503. |
| GET | `/openapi.json` | OpenAPI contract. `/docs` and `/redoc` only when `DOCINTEL_DOCS_ENABLED=true`. |

Uploads are accepted only when the extension, the declared part Content-Type and the file signature all agree. Errors are RFC 9457 `application/problem+json` with `code` (`file_too_large`, `unsupported_file_type`, `invalid_file`, `validation_error`, `internal_error`) and `correlation_id`. Every response carries `X-Correlation-ID`.

Example:

```sh
curl -F "file=@sample.pdf;type=application/pdf" http://localhost:8000/api/v1/documents/metadata
```

The service has no authentication yet. Run it on a private network only, reachable from the backend.

## Configuration

Environment variables, validated at startup (invalid values stop the service):

| Variable | Default | Meaning |
|---|---|---|
| `DOCINTEL_MAX_UPLOAD_BYTES` | `20971520` (20 MiB) | Maximum upload size. |
| `DOCINTEL_UPLOAD_TMP_DIR` | `<system temp>/document-intelligence-ai-uploads` | Private directory for staged uploads. Use an absolute path. |
| `DOCINTEL_UPLOAD_TTL_SECONDS` | `900` | Leftover staged files older than this are swept. |
| `DOCINTEL_SWEEP_INTERVAL_SECONDS` | `300` | How often the sweep runs. |
| `DOCINTEL_LOG_LEVEL` | `INFO` | Log level. Logs are JSON lines and never contain filenames or document content. |
| `DOCINTEL_DOCS_ENABLED` | `false` | Serve `/docs` and `/redoc`. |

## CLI

```sh
uv run python -m document_intelligence_ai.file_metadata <file>   # JSON metadata for a local file
uv run python -m document_intelligence_ai.main                   # service info
uv run document-intelligence-ai                                  # console script
```

## Development

```sh
uv run pytest          # tests
uv run ruff check      # lint
uv run ruff format     # format
uv run pyright         # type check
uv build               # wheel and sdist
```

CI (`.github/workflows/ci.yml`) runs all of these on Linux and fails if any PDF ends up in the built packages.

## Docker

```sh
docker build -t enterprise-ai-extension-platform:0.1.0 .
docker run --rm -p 8000:8000 enterprise-ai-extension-platform:0.1.0
```

The image runs as a non-root user, stages uploads in a private `/var/tmp/docintel-uploads`, and has a health check on `/health/live`.
