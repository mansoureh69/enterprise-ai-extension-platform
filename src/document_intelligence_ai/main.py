import functools
import importlib.metadata
from datetime import UTC, datetime

PACKAGE_NAME = "document-intelligence-ai"
VERSION_FALLBACK = "0.0.0+unknown"


@functools.cache
def get_version() -> str:
    """Return the installed package version (single source: pyproject.toml)."""
    try:
        return importlib.metadata.version(PACKAGE_NAME)
    except importlib.metadata.PackageNotFoundError:
        return VERSION_FALLBACK


def get_service_info() -> dict[str, str]:
    return {
        "service": "Document Intelligence",
        "version": get_version(),
        "status": "running",
        "timestamp": datetime.now(UTC).isoformat(),
    }


if __name__ == "__main__":
    print(get_service_info())
