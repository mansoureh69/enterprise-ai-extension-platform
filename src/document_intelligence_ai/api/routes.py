"""Versioned business routes (`/api/v1`)."""

from typing import Annotated, Any

from fastapi import APIRouter, File, Request, UploadFile

from document_intelligence_ai.api.uploads import process_upload
from document_intelligence_ai.schemas import FileMetadata, ProblemDetails

API_PREFIX = "/api/v1"
METADATA_PATH = f"{API_PREFIX}/documents/metadata"

router = APIRouter(prefix=API_PREFIX, tags=["documents"])

_PROBLEM_RESPONSES: dict[int | str, dict[str, Any]] = {
    400: {"model": ProblemDetails, "description": "Malformed or over-limit form"},
    413: {"model": ProblemDetails, "description": "File too large"},
    415: {"model": ProblemDetails, "description": "Unsupported file type"},
    422: {"model": ProblemDetails, "description": "Invalid file or request"},
    500: {"model": ProblemDetails, "description": "Internal error"},
}


@router.post(
    "/documents/metadata",
    response_model=FileMetadata,
    responses=_PROBLEM_RESPONSES,
    # One file part, few fields: bounds per-request parser work (SEC-004).
    form_limits={"max_files": 1, "max_fields": 4},
    summary="Return metadata for an uploaded PDF or PNG",
)
def document_metadata(
    request: Request, file: Annotated[UploadFile, File()]
) -> FileMetadata:
    # Plain `def`: blocking file I/O runs in the threadpool.
    state = request.app.state
    return process_upload(file, state.settings, state.upload_store)
