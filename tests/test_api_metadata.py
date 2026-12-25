"""CS-006/CS-010 upload endpoint: happy, malicious, malformed, oversized,
cleanup and concurrency. Every case also checks the private dir is empty."""

import json
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from document_intelligence_ai import upload_storage
from document_intelligence_ai.api.uploads import sanitise_filename
from document_intelligence_ai.schemas import FileMetadata, ProblemDetails

from .conftest import (
    METADATA_URL,
    PDF_BYTES,
    PNG_BYTES,
    SMALL_CAP,
    LogCapture,
    multipart_body,
)


@pytest.fixture(autouse=True)
def private_dir_empty_afterwards(upload_dir: Path) -> Iterator[None]:
    yield
    assert not upload_dir.exists() or list(upload_dir.iterdir()) == []


def _upload(
    client: TestClient, name: str, data: bytes, content_type: str
) -> tuple[int, dict[str, object]]:
    response = client.post(METADATA_URL, files={"file": (name, data, content_type)})
    return response.status_code, response.json()


def _problem_code(body: dict[str, object]) -> object:
    return ProblemDetails.model_validate(body).code.value


# --- happy path ------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "data", "content_type", "mime"),
    [
        ("report.pdf", PDF_BYTES, "application/pdf", "application/pdf"),
        ("scan.PNG", PNG_BYTES, "image/png", "image/png"),
    ],
)
def test_happy_path(
    client: TestClient,
    upload_dir: Path,
    name: str,
    data: bytes,
    content_type: str,
    mime: str,
) -> None:
    response = client.post(METADATA_URL, files={"file": (name, data, content_type)})
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    body = response.json()
    metadata = FileMetadata.model_validate(body)
    assert metadata.name == name
    assert metadata.size_bytes == len(data)
    assert metadata.mime_type == mime
    assert metadata.is_supported is True
    assert metadata.created_at is None
    assert body["modified_at"].endswith("Z")
    assert "path" not in body
    assert str(upload_dir) not in response.text
    assert upload_storage.FILE_PREFIX not in response.text


# --- malicious ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "data", "content_type", "status", "code"),
    [
        ("x.pdf", b"plain text pretending", "application/pdf", 422, "invalid_file"),
        ("x.pdf", PDF_BYTES, "image/png", 422, "invalid_file"),
        ("x.pdf", PNG_BYTES, "application/pdf", 422, "invalid_file"),
        ("x.png", PDF_BYTES, "image/png", 422, "invalid_file"),
        ("x.txt", PDF_BYTES, "application/pdf", 415, "unsupported_file_type"),
        ("x.pdf", PDF_BYTES, "text/plain", 415, "unsupported_file_type"),
        ("x.pdf", PDF_BYTES, "application/octet-stream", 415, "unsupported_file_type"),
        ("x.pdf.exe", PDF_BYTES, "application/pdf", 415, "unsupported_file_type"),
        (
            "../../etc/passwd",
            PDF_BYTES,
            "application/pdf",
            415,
            "unsupported_file_type",
        ),
    ],
)
def test_spoofed_and_disagreeing_layers(
    client: TestClient,
    name: str,
    data: bytes,
    content_type: str,
    status: int,
    code: str,
) -> None:
    got_status, body = _upload(client, name, data, content_type)
    assert (got_status, _problem_code(body)) == (status, code)


def test_polyglot_png_is_accepted_by_magic_only(client: TestClient) -> None:
    # Documents the ADR-009 caveat: magic bytes are not proof of validity.
    polyglot = PNG_BYTES + b"<html><script>alert(1)</script></html>"
    status, body = _upload(client, "x.png", polyglot, "image/png")
    assert status == 200
    assert body["is_supported"] is True
    assert body["mime_type"] == "image/png"


def test_valid_prefix_with_garbage_is_accepted(client: TestClient) -> None:
    status, body = _upload(client, "x.pdf", b"%PDF-" + b"\xff" * 50, "application/pdf")
    assert status == 200
    assert body["size_bytes"] == 55


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("..\\..\\x.pdf", "x.pdf"),
        ("C:\\Users\\victim\\y.pdf", "y.pdf"),
        ("/etc/z.pdf", "z.pdf"),
        ("a/../b.pdf", "b.pdf"),
    ],
)
def test_path_traversal_names_reduced_to_basename(
    client: TestClient, raw: str, expected: str
) -> None:
    status, body = _upload(client, raw, PDF_BYTES, "application/pdf")
    assert status == 200
    assert body["name"] == expected


def test_nul_and_control_characters_in_filename(client: TestClient) -> None:
    content, headers = multipart_body(
        [("file", "a\x00b\x07c.pdf", "application/pdf", PDF_BYTES)]
    )
    response = client.post(METADATA_URL, content=content, headers=headers)
    assert response.status_code == 200
    name = response.json()["name"]
    assert name.endswith(".pdf")
    assert all(ch.isprintable() for ch in name)


def test_very_long_filename(client: TestClient) -> None:
    long_name = "a" * 10_000 + ".pdf"
    response = client.post(
        METADATA_URL, files={"file": (long_name, PDF_BYTES, "application/pdf")}
    )
    # The multipart parser refuses the oversized part header (FastAPI turns it
    # into a 400); either way the name is never echoed.
    assert response.status_code == 400
    assert response.json()["code"] == "validation_error"
    assert "a" * 300 not in response.text


def test_server_path_form_field_is_ignored(client: TestClient) -> None:
    response = client.post(
        METADATA_URL,
        files={"file": ("doc.pdf", PDF_BYTES, "application/pdf")},
        data={"path": "/etc/passwd", "file_path": "C:\\Windows\\win.ini"},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "doc.pdf"
    assert "passwd" not in response.text and "win.ini" not in response.text


def test_sanitise_filename_units() -> None:
    assert sanitise_filename(None) == "upload"
    assert sanitise_filename("") == "upload"
    assert sanitise_filename("..") == "upload"
    assert sanitise_filename("dir/..") == "upload"
    assert sanitise_filename("\x00\x01") == "upload"
    assert sanitise_filename("ok.png") == "ok.png"
    assert len(sanitise_filename("b" * 5000)) == 255


# --- malformed -----------------------------------------------------------------


@pytest.mark.parametrize(
    "data", [b"", b"%PD", b"\x89PNG\r\n"], ids=["empty", "pdf-trunc", "png-trunc"]
)
def test_empty_or_truncated_signature(client: TestClient, data: bytes) -> None:
    for name, content_type in (("x.pdf", "application/pdf"), ("x.png", "image/png")):
        status, body = _upload(client, name, data, content_type)
        assert (status, _problem_code(body)) == (422, "invalid_file")


def test_missing_part_content_type(client: TestClient) -> None:
    content, headers = multipart_body([("file", "x.pdf", None, PDF_BYTES)])
    response = client.post(METADATA_URL, content=content, headers=headers)
    assert response.status_code == 415
    assert _problem_code(response.json()) == "unsupported_file_type"


@pytest.mark.parametrize(
    "request_kwargs",
    [
        {"files": {"document": ("x.pdf", PDF_BYTES, "application/pdf")}},
        {"data": {"other": "value"}},
        {"content": b"raw bytes", "headers": {"content-type": "application/pdf"}},
        {"json": {"file": "x.pdf"}},
        {},
    ],
    ids=["wrong-field", "no-file-part", "raw-body", "json", "empty"],
)
def test_missing_or_wrong_part(
    client: TestClient, request_kwargs: dict[str, object]
) -> None:
    response = client.post(METADATA_URL, **request_kwargs)  # type: ignore[arg-type]
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert _problem_code(response.json()) == "validation_error"


def test_field_without_filename_is_not_a_file(client: TestClient) -> None:
    content, headers = multipart_body([("file", None, None, PDF_BYTES)])
    response = client.post(METADATA_URL, content=content, headers=headers)
    assert response.status_code == 422
    assert _problem_code(response.json()) == "validation_error"


def test_multiple_files_rejected_by_form_limits(client: TestClient) -> None:
    """SEC-004: route form limit max_files=1."""
    response = client.post(
        METADATA_URL,
        files=[
            ("file", ("a.pdf", PDF_BYTES, "application/pdf")),
            ("file", ("b.png", PNG_BYTES, "image/png")),
        ],
    )
    assert response.status_code == 400
    assert response.headers["content-type"] == "application/problem+json"
    assert _problem_code(response.json()) == "validation_error"


def test_too_many_fields_rejected_by_form_limits(client: TestClient) -> None:
    """SEC-004: route form limit max_fields=4."""
    fields = [(f"f{i}", None, None, b"v") for i in range(5)]
    content, headers = multipart_body(
        [*fields, ("file", "x.pdf", "application/pdf", PDF_BYTES)]
    )
    response = client.post(METADATA_URL, content=content, headers=headers)
    assert response.status_code == 400
    assert response.headers["content-type"] == "application/problem+json"
    assert _problem_code(response.json()) == "validation_error"


# --- oversized -------------------------------------------------------------------


def test_exactly_at_limit_succeeds(client: TestClient) -> None:
    data = PDF_BYTES + b"x" * (SMALL_CAP - len(PDF_BYTES))
    status, body = _upload(client, "x.pdf", data, "application/pdf")
    assert (status, body["size_bytes"]) == (200, SMALL_CAP)


def test_one_byte_over_file_cap(client: TestClient) -> None:
    data = PDF_BYTES + b"x" * (SMALL_CAP - len(PDF_BYTES) + 1)
    status, body = _upload(client, "x.pdf", data, "application/pdf")
    assert (status, _problem_code(body)) == (413, "file_too_large")


def test_content_length_over_limit_rejected_before_copy(
    app: FastAPI, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[int] = []
    store = app.state.upload_store
    original = store.save

    def spy(stream: object, max_bytes: int) -> object:
        calls.append(max_bytes)
        return original(stream, max_bytes)

    monkeypatch.setattr(store, "save", spy)
    data = PDF_BYTES + b"x" * 100_000
    response = client.post(
        METADATA_URL, files={"file": ("x.pdf", data, "application/pdf")}
    )
    assert response.status_code == 413
    assert response.headers["content-type"] == "application/problem+json"
    assert _problem_code(response.json()) == "file_too_large"
    assert response.json()["correlation_id"] == response.headers["x-correlation-id"]
    assert calls == []


def _chunked_body() -> Iterator[bytes]:
    content, _ = multipart_body([("file", "x.pdf", "application/pdf", PDF_BYTES)])
    head, tail = content[:-40], content[-40:]
    yield head
    for _ in range(20):
        yield b"x" * 10_000
    yield tail


def test_chunked_body_over_limit(client: TestClient) -> None:
    _, headers = multipart_body([])
    response = client.post(METADATA_URL, content=_chunked_body(), headers=headers)
    assert "content-length" not in {k.lower() for k in headers}
    assert response.status_code == 413
    assert _problem_code(response.json()) == "file_too_large"
    assert "x-correlation-id" in response.headers


def test_understated_content_length(client: TestClient) -> None:
    content, headers = multipart_body(
        [("file", "x.pdf", "application/pdf", PDF_BYTES + b"x" * 100_000)]
    )
    response = client.post(
        METADATA_URL, content=content, headers={**headers, "content-length": "100"}
    )
    assert response.status_code == 413
    assert _problem_code(response.json()) == "file_too_large"


# --- cleanup failure ---------------------------------------------------------------


def test_cleanup_failure_still_200_and_log_has_no_filename(
    client: TestClient,
    logs: LogCapture,
    monkeypatch: pytest.MonkeyPatch,
    app: FastAPI,
) -> None:
    def failing_unlink(path: object) -> None:
        raise PermissionError(f"cannot remove {path}")

    monkeypatch.setattr(upload_storage.os, "unlink", failing_unlink)
    response = client.post(
        METADATA_URL,
        files={"file": ("distinctive-name-QX7.pdf", PDF_BYTES, "application/pdf")},
    )
    monkeypatch.undo()
    assert response.status_code == 200
    correlation_id = response.headers["x-correlation-id"]
    cleanup = [r for r in logs.records if r["message"] == "upload_cleanup_failed"]
    assert len(cleanup) == 1
    assert cleanup[0]["correlation_id"] == correlation_id
    assert "distinctive-name-QX7" not in logs.text
    assert upload_storage.FILE_PREFIX not in logs.text
    assert app.state.upload_store.sweep(-1) == 1


# --- concurrency -------------------------------------------------------------------


def test_parallel_uploads_are_isolated(client: TestClient) -> None:
    def one(index: int) -> tuple[int, int, str, int]:
        valid = index % 3 != 0
        data = (PDF_BYTES if valid else b"nope") + b"x" * index
        response = client.post(
            METADATA_URL,
            files={"file": (f"doc-{index}.pdf", data, "application/pdf")},
        )
        body = response.json()
        return index, response.status_code, json.dumps(body), len(data)

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(one, range(24)))

    for index, status, raw, size in results:
        body = json.loads(raw)
        if index % 3 != 0:
            assert status == 200
            assert body["name"] == f"doc-{index}.pdf"
            assert body["size_bytes"] == size
        else:
            assert (status, body["code"]) == (422, "invalid_file")
