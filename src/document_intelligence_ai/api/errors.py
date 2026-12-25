"""RFC 9457 problem+json responses and exception handlers (ADR-008).

`detail` always comes from fixed strings; exception text, paths, tracebacks and
submitted input never reach the client.
"""

import json
from collections.abc import Mapping
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from document_intelligence_ai.errors import DocumentError
from document_intelligence_ai.logging_config import correlation_id_var, get_logger
from document_intelligence_ai.schemas import ErrorCode, ProblemDetails

PROBLEM_JSON = "application/problem+json"
INTERNAL_TITLE = "Internal Server Error"
INTERNAL_DETAIL = "An unexpected error occurred."

logger = get_logger("api")


def _fallback_response() -> Response:
    body = {
        "type": "about:blank",
        "title": INTERNAL_TITLE,
        "status": 500,
        "detail": INTERNAL_DETAIL,
        "code": ErrorCode.internal_error.value,
        "correlation_id": correlation_id_var.get(),
    }
    return Response(json.dumps(body), status_code=500, media_type=PROBLEM_JSON)


def problem_response(
    status: int,
    code: ErrorCode,
    title: str,
    detail: str,
    headers: Mapping[str, str] | None = None,
) -> Response:
    try:
        problem = ProblemDetails(
            title=title,
            status=status,
            detail=detail,
            code=code,
            correlation_id=correlation_id_var.get(),
        )
        return JSONResponse(
            problem.model_dump(mode="json", exclude_none=True),
            status_code=status,
            media_type=PROBLEM_JSON,
            headers=headers,
        )
    except Exception:
        return _fallback_response()


def document_error_response(error: DocumentError) -> Response:
    return problem_response(error.http_status, error.code, error.title, error.detail)


def internal_error_response() -> Response:
    return problem_response(
        500, ErrorCode.internal_error, INTERNAL_TITLE, INTERNAL_DETAIL
    )


def log_unhandled(exc: BaseException) -> None:
    """Log only the exception class name; the correlation id comes from context."""
    logger.error("unhandled_exception", extra={"error_type": type(exc).__name__})


async def _handle_document_error(request: Request, exc: Exception) -> Response:
    if isinstance(exc, DocumentError):
        return document_error_response(exc)
    return internal_error_response()


async def _handle_validation_error(request: Request, exc: Exception) -> Response:
    # Never echo `errors()`: entries carry the submitted input.
    return problem_response(
        422,
        ErrorCode.validation_error,
        "Validation error",
        "The request is missing required data or is malformed.",
    )


async def _handle_http_error(request: Request, exc: Exception) -> Response:
    status = exc.status_code if isinstance(exc, StarletteHTTPException) else 500
    code = (
        ErrorCode.validation_error if 400 <= status < 500 else ErrorCode.internal_error
    )
    try:
        phrase = HTTPStatus(status)
        title, detail = phrase.phrase, phrase.description
    except ValueError:
        title, detail = "Error", "The request could not be processed."
    headers = exc.headers if isinstance(exc, StarletteHTTPException) else None
    return problem_response(status, code, title, detail, headers=headers)


async def _handle_unexpected(request: Request, exc: Exception) -> Response:
    log_unhandled(exc)
    return internal_error_response()


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DocumentError, _handle_document_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_error)
    app.add_exception_handler(Exception, _handle_unexpected)
