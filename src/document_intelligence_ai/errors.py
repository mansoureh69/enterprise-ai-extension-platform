"""Framework-free domain errors with fixed, client-safe titles and details."""

from typing import ClassVar

from document_intelligence_ai.schemas import ErrorCode


class DocumentError(ValueError):
    """Base for upload errors. Messages are fixed strings, never paths or input."""

    code: ClassVar[ErrorCode] = ErrorCode.invalid_file
    http_status: ClassVar[int] = 422
    title: ClassVar[str] = "Invalid file"
    detail: ClassVar[str] = "The uploaded file is not valid."

    def __init__(self) -> None:
        super().__init__(self.detail)


class UnsupportedFileType(DocumentError):
    code = ErrorCode.unsupported_file_type
    http_status = 415
    title = "Unsupported file type"
    detail = "Only PDF and PNG files are supported."


class FileTooLarge(DocumentError):
    code = ErrorCode.file_too_large
    http_status = 413
    title = "File too large"
    detail = "The uploaded file exceeds the maximum allowed size."


class InvalidFile(DocumentError):
    code = ErrorCode.invalid_file
    http_status = 422
    title = "Invalid file"
    detail = "The file content is empty or does not match its declared type."
