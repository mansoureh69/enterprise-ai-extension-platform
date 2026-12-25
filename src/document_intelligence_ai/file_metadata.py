import argparse
import json
import mimetypes
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path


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
    if sys.platform == "win32" and sys.version_info < (3, 12):
        # Older Windows versions of Python report creation time in st_ctime.
        created_at = file_stat.st_ctime

    return {
        "name": path.name,
        "path": str(path),
        "extension": extension,
        "size_bytes": size_bytes,
        "is_supported": is_supported,
        "mime_type": mime_type,
        "created_at": (
            datetime.fromtimestamp(created_at, timezone.utc).isoformat()
            if created_at is not None
            else None
        ),
        "modified_at": datetime.fromtimestamp(file_stat.st_mtime, timezone.utc).isoformat(),
    }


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
