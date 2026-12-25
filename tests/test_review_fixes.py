"""Fix round 1 (20261225-sprint1-upload-api): REV-001..010, SEC-001/003/004/006/007."""

import asyncio
import io
import logging
import os
import sys
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from typing import BinaryIO

import pytest
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.testclient import TestClient

from document_intelligence_ai.api import app as app_module
from document_intelligence_ai.api.app import create_app
from document_intelligence_ai.api.uploads import MAX_FILENAME_CHARS, sanitise_filename
from document_intelligence_ai.config import (
    MAX_UPLOAD_BYTES_LIMIT,
    ConfigError,
    Settings,
    load_settings,
)
from document_intelligence_ai.logging_config import JsonFormatter, get_logger
from document_intelligence_ai.upload_storage import FILE_PREFIX, TempDirUploadStore

from .conftest import METADATA_URL, PDF_BYTES, LogCapture

posix_only = pytest.mark.skipif(sys.platform == "win32", reason="POSIX owner/mode")


@contextmanager
def _capture() -> Iterator[LogCapture]:
    capture = LogCapture()
    handler = logging.StreamHandler(capture.stream)
    handler.setFormatter(JsonFormatter())
    logger = get_logger()
    logger.addHandler(handler)
    try:
        yield capture
    finally:
        logger.removeHandler(handler)


@pytest.fixture
def captured() -> Iterator[LogCapture]:
    with _capture() as capture:
        yield capture


# --- REV-001 / SEC-001: body limit independent of path and root_path ----------


def test_chunked_body_limited_under_root_path(tmp_path: Path) -> None:
    """Streaming count (no Content-Length) also applies behind a prefix."""
    app = create_app(Settings(upload_tmp_dir=tmp_path / "rp", max_upload_bytes=1000))

    def chunks() -> Iterator[bytes]:
        yield b"--b\r\n" + b"x" * 100_000

    with TestClient(app, root_path="/svc") as client:
        response = client.post(
            "/svc" + METADATA_URL,
            content=chunks(),
            headers={"content-type": "multipart/form-data; boundary=b"},
        )
    assert response.status_code == 413
    assert response.json()["code"] == "file_too_large"


def test_body_limit_applies_to_every_path(client: TestClient) -> None:
    response = client.post("/no/such/route", content=b"x" * 100_000)
    assert response.status_code == 413
    assert response.headers["content-type"] == "application/problem+json"


def test_early_413_logs_route_template(tmp_path: Path) -> None:
    """REV-009: the early 413 names the known route, also under a root path."""
    app = create_app(Settings(upload_tmp_dir=tmp_path / "rp", max_upload_bytes=1000))
    with TestClient(app, root_path="/svc") as client:
        with _capture() as captured:  # after lifespan configured logging
            big = {"file": ("x.pdf", PDF_BYTES + b"x" * 100_000, "application/pdf")}
            assert client.post("/svc" + METADATA_URL, files=big).status_code == 413
            assert client.post("/svc/x", content=b"x" * 100_000).status_code == 413
    routes = [r["route"] for r in captured.records if r["message"] == "request"]
    assert routes == [METADATA_URL, "unmatched"]


# --- REV-003 / SEC-006: extension from the untruncated name -------------------


def test_long_pdf_name_keeps_extension(client: TestClient) -> None:
    long_name = "a" * 296 + ".pdf"
    response = client.post(
        METADATA_URL, files={"file": (long_name, PDF_BYTES, "application/pdf")}
    )
    assert response.status_code == 200
    body = response.json()
    assert len(body["name"]) == MAX_FILENAME_CHARS
    assert body["name"].endswith(".pdf") and body["extension"] == ".pdf"


def test_truncation_cannot_hide_real_extension(client: TestClient) -> None:
    name = "a" * 251 + ".pdf" + ".exe"
    response = client.post(
        METADATA_URL, files={"file": (name, PDF_BYTES, "application/pdf")}
    )
    assert response.status_code == 415
    assert response.json()["code"] == "unsupported_file_type"


def test_sanitise_filename_truncates_stem() -> None:
    assert sanitise_filename("a" * 251 + ".pdf.exe").endswith(".exe")
    assert len(sanitise_filename("a" * 251 + ".pdf.exe")) == MAX_FILENAME_CHARS
    assert sanitise_filename("x." + "y" * 400) == ("x." + "y" * 400)[:255]


# --- REV-004 / SEC-003: private upload directory, metadata from the fd --------


def test_directory_that_is_a_file_rejected(tmp_path: Path) -> None:
    target = tmp_path / "file"
    target.write_bytes(b"x")
    with pytest.raises(ConfigError) as info:
        TempDirUploadStore(target).ensure_directory()
    assert str(tmp_path) not in str(info.value)


def test_symlinked_directory_rejected(tmp_path: Path) -> None:
    real = tmp_path / "real"
    real.mkdir()
    link = tmp_path / "link"
    try:
        link.symlink_to(real, target_is_directory=True)
    except OSError:
        pytest.skip("symlinks need extra privilege on this host")
    with pytest.raises(ConfigError):
        TempDirUploadStore(link).ensure_directory()


def test_startup_fails_on_unsafe_directory(tmp_path: Path) -> None:
    target = tmp_path / "file"
    target.write_bytes(b"x")
    with (
        pytest.raises(ConfigError),
        TestClient(create_app(Settings(upload_tmp_dir=target))),
    ):
        pass


@posix_only
def test_group_accessible_directory_rejected(tmp_path: Path) -> None:
    shared = tmp_path / "shared"
    shared.mkdir()
    shared.chmod(0o750)
    with pytest.raises(ConfigError):
        TempDirUploadStore(shared).ensure_directory()


@posix_only
def test_directory_owned_by_other_user_rejected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    private = tmp_path / "private"
    private.mkdir(mode=0o700)
    monkeypatch.setattr(os, "geteuid", lambda: os.stat(private).st_uid + 1)
    with pytest.raises(ConfigError):
        TempDirUploadStore(private).ensure_directory()


def test_save_does_not_recheck_directory_after_startup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = TempDirUploadStore(tmp_path / "private")
    store.ensure_directory()
    calls: list[int] = []
    monkeypatch.setattr(store, "ensure_directory", lambda: calls.append(1))
    with store.save(io.BytesIO(PDF_BYTES), max_bytes=1000) as stored:
        assert stored.size == len(PDF_BYTES)
        assert abs(stored.modified_at - time.time()) < 60
    assert calls == []


def _forbidden_apply(fn: Callable[[Path], object]) -> object:
    raise AssertionError("route used the internal path")


def test_route_never_reopens_stored_file_by_path(
    app: FastAPI, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = app.state.upload_store
    original = store.save

    @contextmanager
    def no_path_access(stream: BinaryIO, max_bytes: int) -> Iterator[object]:
        with original(stream, max_bytes) as stored:
            yield SimpleNamespace(
                head=stored.head,
                size=stored.size,
                modified_at=stored.modified_at,
                apply=_forbidden_apply,
            )

    monkeypatch.setattr(store, "save", no_path_access)
    response = client.post(
        METADATA_URL, files={"file": ("x.pdf", PDF_BYTES, "application/pdf")}
    )
    assert response.status_code == 200
    assert response.json()["size_bytes"] == len(PDF_BYTES)


# --- SEC-007 / REV-012: settings bounds ---------------------------------------


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("DOCINTEL_UPLOAD_TTL_SECONDS", "59"),
        ("DOCINTEL_UPLOAD_TMP_DIR", "relative/uploads"),
        ("DOCINTEL_MAX_UPLOAD_BYTES", str(MAX_UPLOAD_BYTES_LIMIT + 1)),
    ],
)
def test_settings_bounds_rejected(name: str, value: str) -> None:
    with pytest.raises(ConfigError) as info:
        load_settings({name: value})
    assert name in str(info.value) and value not in str(info.value)


def test_settings_bounds_accepted(tmp_path: Path) -> None:
    settings = load_settings(
        {
            "DOCINTEL_UPLOAD_TTL_SECONDS": "60",
            "DOCINTEL_UPLOAD_TMP_DIR": str(tmp_path.absolute()),
            "DOCINTEL_MAX_UPLOAD_BYTES": str(MAX_UPLOAD_BYTES_LIMIT),
        }
    )
    assert settings.upload_ttl_seconds == 60
    assert settings.max_upload_bytes == MAX_UPLOAD_BYTES_LIMIT


# --- REV-006: periodic sweeper ------------------------------------------------


def _fast_sweep_settings() -> Settings:
    # model_construct skips the >= 1 s interval bound so the loop spins quickly.
    return Settings.model_construct(sweep_interval_seconds=0, upload_ttl_seconds=60)


def _aged_upload(store_dir: Path) -> Path:
    path = store_dir / f"{FILE_PREFIX}aged"
    path.write_bytes(b"x")
    old = time.time() - 3600
    os.utime(path, (old, old))
    return path


async def _until(condition: Callable[[], bool], timeout: float = 5.0) -> None:
    deadline = time.monotonic() + timeout
    while not condition():
        assert time.monotonic() < deadline, "condition not reached"
        await asyncio.sleep(0.01)


def test_sweeper_removes_aged_file_and_survives_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, captured: LogCapture
) -> None:
    store = TempDirUploadStore(tmp_path / "private")
    store.ensure_directory()
    aged = _aged_upload(tmp_path / "private")
    real_sweep = store.sweep
    calls: list[float] = []

    def flaky_sweep(older_than: float) -> int:
        calls.append(older_than)
        if len(calls) == 1:
            raise RuntimeError("sweep failed at /secret/path")
        return real_sweep(older_than)

    monkeypatch.setattr(store, "sweep", flaky_sweep)

    async def scenario() -> None:
        task = asyncio.create_task(
            app_module._sweep_periodically(store, _fast_sweep_settings())
        )
        await _until(lambda: not aged.exists())
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(scenario())
    assert len(calls) >= 2 and calls[0] == 60
    errors = [r for r in captured.records if r["message"] == "unhandled_exception"]
    assert [r["error_type"] for r in errors] == ["RuntimeError"]
    assert "secret" not in captured.text


def test_sweeper_cancelled_on_shutdown(
    settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    events: list[str] = []

    async def fake_sweeper(store: object, settings: object) -> None:
        events.append("started")
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            events.append("cancelled")
            raise

    monkeypatch.setattr(app_module, "_sweep_periodically", fake_sweeper)
    app = create_app(settings)
    with TestClient(app):
        assert app.state.ready is True
    assert events == ["started", "cancelled"]
    assert app.state.ready is False


# --- REV-006 / REV-008: exception after the response started ------------------


def test_exception_after_response_start_logged_as_500(
    app: FastAPI, client: TestClient, logs: LogCapture
) -> None:
    def broken_stream() -> Iterator[bytes]:
        yield b"partial"
        raise RuntimeError("mid-stream failure at /secret/path")

    @app.get("/test-only/stream")
    def stream() -> StreamingResponse:  # test-only route failing mid-stream
        return StreamingResponse(broken_stream())

    response = client.get("/test-only/stream")
    assert response.status_code == 200  # headers were already sent
    assert response.text == "partial"
    requests = [r for r in logs.records if r["message"] == "request"]
    assert [(r["route"], r["status"]) for r in requests] == [("/test-only/stream", 500)]
    errors = [r for r in logs.records if r["message"] == "unhandled_exception"]
    assert [r["error_type"] for r in errors] == ["RuntimeError"]
    assert "secret" not in logs.text
