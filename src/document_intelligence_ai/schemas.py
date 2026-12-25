"""HTTP contract models (leaf: pure Pydantic, no fastapi/starlette/api imports)."""

from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class FileMetadata(BaseModel):
    """Metadata of an uploaded file. Never carries a server path."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str
    extension: str
    size_bytes: int = Field(ge=0)
    is_supported: bool
    mime_type: str | None
    created_at: datetime | None
    modified_at: datetime


class ServiceInfo(BaseModel):
    service: str
    version: str
    status: str
    timestamp: datetime


class Health(BaseModel):
    status: Literal["ok", "ready", "not_ready"]
    version: str | None = None


class ErrorCode(StrEnum):
    file_too_large = "file_too_large"
    unsupported_file_type = "unsupported_file_type"
    invalid_file = "invalid_file"
    validation_error = "validation_error"
    internal_error = "internal_error"


class ProblemDetails(BaseModel):
    """RFC 9457 problem document with the `code` and `correlation_id` extensions."""

    model_config = ConfigDict(extra="forbid")

    type: str = "about:blank"
    title: str
    status: int
    detail: str
    instance: str | None = None
    code: ErrorCode
    correlation_id: str
