import argparse
import json
import mimetypes
import stat
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Literal

from document_intelligence_ai.schemas import FileMetadata

type FileType = Literal["pdf", "png"]

MIME_TYPES: dict[FileType, str] = {"pdf": "application/pdf", "png": "image/png"}
_SIGNATURES: tuple[tuple[bytes, FileType], ...] = (
    (b"%PDF-", "pdf"),
    (b"\x89PNG\r\n\x1a\n", "png"),
)
SNIFF_BYTES = 8


def get_file_metadata(file_path: str | Path) -> dict[str, str | int | bool | None]:
    """Return file metadata, raising ValueError if the file size is invalid."""
    path = Path(file_path).absolute()
    file_stat = path.stat()
    if not stat.S_ISREG(file_stat.st_mode):
        raise ValueError(f"Not a regular file: {path}")

    size_bytes = file_stat.st_size
    if type(size_bytes) is not int or size_bytes < 0:
        raise ValueError(f"File size must be a non-negative integer: {size_bytes!r}")

    extension = path.suffix
    is_supported = extension.lower() in {".pdf", ".png"}
    mime_type, _ = mimetypes.guess_type(path.name)
    created_at = getattr(file_stat, "st_birthtime", None)

    return {
        "name": path.name,
        "path": str(path),
        "extension": extension,
        "size_bytes": size_bytes,
        "is_supported": is_supported,
        "mime_type": mime_type,
        "created_at": (
            datetime.fromtimestamp(created_at, UTC).isoformat()
            if created_at is not None
            else None
        ),
        "modified_at": datetime.fromtimestamp(file_stat.st_mtime, UTC).isoformat(),
    }


def sniff_file_type(head: bytes) -> FileType | None:
    """Detect PDF/PNG by leading signature. Not proof that the document is valid."""
    for signature, file_type in _SIGNATURES:
        if head.startswith(signature):
            return file_type
    return None


def extract_metadata(path: Path, *, display_name: str | None = None) -> FileMetadata:
    """Content-based metadata for an uploaded file; never includes the path.

    `is_supported` and `mime_type` come from the magic bytes; `created_at` is
    None because an upload's creation time on the server is meaningless.
    """
    file_stat = path.stat()
    if not stat.S_ISREG(file_stat.st_mode):
        raise ValueError("Not a regular file")
    with path.open("rb") as file:
        head = file.read(SNIFF_BYTES)
    name = path.name if display_name is None else display_name
    return upload_metadata(name, head, file_stat.st_size, file_stat.st_mtime)


def upload_metadata(
    name: str, head: bytes, size_bytes: int, modified_at: float
) -> FileMetadata:
    """Metadata from already-read facts (display name, leading bytes, size, mtime)."""
    file_type = sniff_file_type(head)
    return FileMetadata(
        name=name,
        extension=PurePosixPath(name).suffix,
        size_bytes=size_bytes,
        is_supported=file_type is not None,
        mime_type=MIME_TYPES[file_type] if file_type is not None else None,
        created_at=None,
        modified_at=datetime.fromtimestamp(modified_at, UTC),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Print a file's metadata as JSON.")
    parser.add_argument("file_path", type=Path, help="Path to a file")
    args = parser.parse_args()

    try:
        metadata = get_file_metadata(args.file_path)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")

    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
