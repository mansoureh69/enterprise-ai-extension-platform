"""Unversioned health probes (ADR-006)."""

from fastapi import APIRouter, Request, Response

from document_intelligence_ai.api.errors import problem_response
from document_intelligence_ai.main import get_version
from document_intelligence_ai.schemas import ErrorCode, Health, ProblemDetails

router = APIRouter(tags=["health"])


@router.get("/health/live", response_model=Health)
def live() -> Health:
    return Health(status="ok", version=get_version())


@router.get(
    "/health/ready",
    response_model=Health,
    responses={503: {"model": ProblemDetails, "description": "Not ready"}},
)
def ready(request: Request) -> Health | Response:
    if getattr(request.app.state, "ready", False):
        return Health(status="ready", version=get_version())
    return problem_response(
        503,
        ErrorCode.internal_error,
        "Service Unavailable",
        "The service is not ready.",
    )
