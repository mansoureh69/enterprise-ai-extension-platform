"""Layered validation of an untrusted multipart upload (ADR-009, ADR-010).

Order: extension -> declared part Content-Type -> capped copy into the store ->
magic bytes -> all layers agree -> metadata. Depends on `UploadStore` only.
"""

from pathlib import PurePosixPath

from fastapi import UploadFile

from document_intelligence_ai.config import Settings
from document_intelligence_ai.errors import InvalidFile, UnsupportedFileType
from document_intelligence_ai.file_metadata import (
    FileType,
    sniff_file_type,
    upload_metadata,
)
from document_intelligence_ai.schemas import FileMetadata
from document_intelligence_ai.upload_storage import UploadStore

MAX_FILENAME_CHARS = 255
FALLBACK_FILENAME = "upload"
_TYPE_BY_EXTENSION: dict[str, FileType] = {".pdf": "pdf", ".png": "png"}
_TYPE_BY_MIME: dict[str, FileType] = {"application/pdf": "pdf", "image/png": "png"}


def sanitise_filename(raw: str | None) -> str:
    """Reduce a client filename to a safe display basename. Never used as a path."""
    if not raw:
        return FALLBACK_FILENAME
    name = PurePosixPath(raw.replace("\\", "/")).name
    name = "".join(ch for ch in name if ch.isprintable())
    if len(name) > MAX_FILENAME_CHARS:
        # Truncate the stem, keep the suffix: the extension check sees the real one.
        suffix = PurePosixPath(name).suffix
        keep = suffix if len(suffix) < MAX_FILENAME_CHARS else ""
        name = name[: MAX_FILENAME_CHARS - len(keep)] + keep
    return name if name not in {"", ".", ".."} else FALLBACK_FILENAME


def _media_type(content_type: str | None) -> str:
    return (content_type or "").split(";", 1)[0].strip().lower()


def process_upload(
    file: UploadFile, settings: Settings, store: UploadStore
) -> FileMetadata:
    name = sanitise_filename(file.filename)
    by_extension = _TYPE_BY_EXTENSION.get(PurePosixPath(name).suffix.lower())
    if by_extension is None:
        raise UnsupportedFileType()
    by_mime = _TYPE_BY_MIME.get(_media_type(file.content_type))
    if by_mime is None:
        raise UnsupportedFileType()

    with store.save(file.file, settings.max_upload_bytes) as stored:
        sniffed = sniff_file_type(stored.head)
        if not (by_extension == by_mime == sniffed):
            raise InvalidFile()
        # Size, mtime and head come from the store's open descriptor: no reopen.
        return upload_metadata(name, stored.head, stored.size, stored.modified_at)
