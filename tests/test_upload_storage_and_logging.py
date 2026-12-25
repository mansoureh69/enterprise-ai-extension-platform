"""CS-010 TempDirUploadStore and CS-009 logging units."""

import io
import json
import logging
import os
import stat
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from document_intelligence_ai import upload_storage
from document_intelligence_ai.errors import FileTooLarge, InvalidFile
from document_intelligence_ai.logging_config import (
    JsonFormatter,
    configure_logging,
    correlation_id_var,
    get_logger,
)
from document_intelligence_ai.upload_storage import (
    CHUNK_SIZE,
    FILE_PREFIX,
    TempDirUploadStore,
)

from .conftest import PNG_BYTES


@pytest.fixture
def store(tmp_path: Path) -> TempDirUploadStore:
    return TempDirUploadStore(tmp_path / "private")


@pytest.fixture
def captured() -> Iterator[io.StringIO]:
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger = get_logger()
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    yield stream
    logger.removeHandler(handler)


def test_save_exposes_head_size_and_internal_path(
    store: TempDirUploadStore, tmp_path: Path
) -> None:
    data = PNG_BYTES + b"x" * (CHUNK_SIZE * 2 + 5)
    with store.save(io.BytesIO(data), max_bytes=len(data)) as stored:
        assert stored.head == PNG_BYTES[:8]
        assert stored.size == len(data)
        path = stored.apply(lambda p: p)
        assert path.parent == tmp_path / "private"
        assert path.name.startswith(FILE_PREFIX)
        assert path.read_bytes() == data
        assert not hasattr(stored, "path")
    assert not path.exists()
    assert list((tmp_path / "private").iterdir()) == []


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX permission bits")
def test_private_permissions(store: TempDirUploadStore, tmp_path: Path) -> None:
    with store.save(io.BytesIO(b"abc"), max_bytes=10) as stored:
        mode = stat.S_IMODE(stored.apply(lambda p: p.stat().st_mode))
        assert mode == 0o600
    assert stat.S_IMODE((tmp_path / "private").stat().st_mode) == 0o700


def test_cap_is_exact(store: TempDirUploadStore, tmp_path: Path) -> None:
    with store.save(io.BytesIO(b"a" * 10), max_bytes=10) as stored:
        assert stored.size == 10
    with pytest.raises(FileTooLarge), store.save(io.BytesIO(b"a" * 11), max_bytes=10):
        pytest.fail("block must not run")
    assert list((tmp_path / "private").iterdir()) == []


def test_error_in_block_still_removes(
    store: TempDirUploadStore, tmp_path: Path
) -> None:
    with pytest.raises(InvalidFile), store.save(io.BytesIO(b"abc"), max_bytes=10):
        raise InvalidFile()
    assert list((tmp_path / "private").iterdir()) == []


def test_cleanup_failure_is_logged_without_name_and_keeps_outcome(
    store: TempDirUploadStore,
    monkeypatch: pytest.MonkeyPatch,
    captured: io.StringIO,
    tmp_path: Path,
) -> None:
    def failing_unlink(path: object) -> None:
        raise PermissionError("denied: " + str(path))

    monkeypatch.setattr(upload_storage.os, "unlink", failing_unlink)
    token = correlation_id_var.set("cid-cleanup")
    try:
        with store.save(io.BytesIO(b"abc"), max_bytes=10) as stored:
            name = stored.apply(lambda p: p.name)
        with pytest.raises(InvalidFile), store.save(io.BytesIO(b"abc"), max_bytes=10):
            raise InvalidFile()  # original error survives the failed cleanup
    finally:
        correlation_id_var.reset(token)
    monkeypatch.undo()

    lines = [json.loads(line) for line in captured.getvalue().splitlines()]
    assert [line["message"] for line in lines] == ["upload_cleanup_failed"] * 2
    assert all(line["correlation_id"] == "cid-cleanup" for line in lines)
    assert name not in captured.getvalue()
    assert "denied" not in captured.getvalue()
    assert store.sweep(older_than=-1) == 2  # leftovers go to the sweep


def _age(path: Path, seconds: float) -> None:
    old = time.time() - seconds
    os.utime(path, (old, old))


def test_sweep_scope(store: TempDirUploadStore, tmp_path: Path) -> None:
    private = tmp_path / "private"
    store.ensure_directory()
    old = private / f"{FILE_PREFIX}old"
    fresh = private / f"{FILE_PREFIX}fresh"
    foreign = private / "not-ours.txt"
    nested = private / f"{FILE_PREFIX}dir"
    outside = tmp_path / f"{FILE_PREFIX}outside"
    for path in (old, fresh, foreign, outside):
        path.write_bytes(b"x")
    nested.mkdir()
    (nested / f"{FILE_PREFIX}inner").write_bytes(b"x")
    for path in (old, foreign, outside, nested / f"{FILE_PREFIX}inner"):
        _age(path, 3600)

    assert store.sweep(older_than=900) == 1
    assert not old.exists()
    assert fresh.exists() and foreign.exists() and outside.exists()
    assert (nested / f"{FILE_PREFIX}inner").exists()


def test_sweep_does_not_follow_symlinks(
    store: TempDirUploadStore, tmp_path: Path
) -> None:
    store.ensure_directory()
    target = tmp_path / f"{FILE_PREFIX}target"
    target.write_bytes(b"keep")
    link = tmp_path / "private" / f"{FILE_PREFIX}link"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("symlinks need extra privilege on this host")
    _age(target, 3600)
    assert store.sweep(older_than=0) == 0
    assert target.exists() and link.is_symlink()


def test_sweep_missing_directory(tmp_path: Path) -> None:
    assert TempDirUploadStore(tmp_path / "absent").sweep(older_than=0) == 0


def test_default_directory_is_under_system_temp() -> None:
    store = TempDirUploadStore()
    assert store._dir.name == upload_storage.DEFAULT_DIR_NAME


def test_formatter_allow_list_drops_unknown_extras() -> None:
    record = logging.LogRecord("x", logging.INFO, __file__, 1, "request", None, None)
    record.__dict__.update(
        {"route": "/r", "status": 200, "filename_extra": "secret.pdf", "body": "BODY"}
    )
    data = json.loads(JsonFormatter().format(record))
    assert set(data) == {
        "timestamp",
        "level",
        "logger",
        "message",
        "route",
        "status",
        "correlation_id",
    }
    assert data["timestamp"].endswith("+00:00")


def test_formatter_never_raises() -> None:
    class Hostile:
        def __str__(self) -> str:
            raise RuntimeError("boom")

    record = logging.LogRecord("x", logging.INFO, __file__, 1, Hostile(), None, None)
    assert json.loads(JsonFormatter().format(record))["message"] == "log_format_error"


def test_configure_logging_level(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging("WARNING")
    logger = get_logger("test")
    logger.info("hidden")
    logger.warning("shown")
    lines = capsys.readouterr().err.splitlines()
    assert [json.loads(line)["message"] for line in lines] == ["shown"]
    configure_logging("INFO")
