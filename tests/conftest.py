"""Shared fixtures. All file content is synthetic; no real documents are used."""

import io
import json
import logging
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from document_intelligence_ai.api.app import create_app
from document_intelligence_ai.config import Settings
from document_intelligence_ai.logging_config import JsonFormatter, get_logger

PDF_BYTES = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF\n"
PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + b"\x00" * 13
METADATA_URL = "/api/v1/documents/metadata"
SMALL_CAP = 1000


class LogCapture:
    def __init__(self) -> None:
        self.stream = io.StringIO()

    @property
    def text(self) -> str:
        return self.stream.getvalue()

    @property
    def records(self) -> list[dict[str, object]]:
        return [json.loads(line) for line in self.text.splitlines() if line]


@pytest.fixture
def upload_dir(tmp_path: Path) -> Path:
    return tmp_path / "uploads"


@pytest.fixture
def settings(upload_dir: Path) -> Settings:
    return Settings(upload_tmp_dir=upload_dir, max_upload_bytes=SMALL_CAP)


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    return create_app(settings)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def logs(client: TestClient) -> Iterator[LogCapture]:
    """Capture service log output (attached after lifespan configured logging)."""
    capture = LogCapture()
    handler = logging.StreamHandler(capture.stream)
    handler.setFormatter(JsonFormatter())
    logger = get_logger()
    logger.addHandler(handler)
    try:
        yield capture
    finally:
        logger.removeHandler(handler)


def multipart_body(
    parts: list[tuple[str, str | None, str | None, bytes]],
    boundary: str = "test-boundary-7f3a",
) -> tuple[bytes, dict[str, str]]:
    """Hand-built multipart body: (field name, filename, content type, data)."""
    chunks: list[bytes] = []
    for name, filename, content_type, data in parts:
        disposition = f'form-data; name="{name}"'
        if filename is not None:
            disposition += f'; filename="{filename}"'
        header = f"--{boundary}\r\nContent-Disposition: {disposition}\r\n"
        if content_type is not None:
            header += f"Content-Type: {content_type}\r\n"
        chunks.append(header.encode("utf-8") + b"\r\n" + data + b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode())
    headers = {"content-type": f"multipart/form-data; boundary={boundary}"}
    return b"".join(chunks), headers
