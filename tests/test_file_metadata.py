"""FR-003 core, FR-004 CLI (unchanged behaviour) and CS-003 content-based additions."""

import json
import os
import subprocess
import sys
from datetime import datetime as dt
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from document_intelligence_ai import file_metadata
from document_intelligence_ai.file_metadata import (
    extract_metadata,
    get_file_metadata,
    sniff_file_type,
)

from .conftest import PDF_BYTES, PNG_BYTES

KEYS = {
    "name",
    "path",
    "extension",
    "size_bytes",
    "is_supported",
    "mime_type",
    "created_at",
    "modified_at",
}


def _write(tmp_path: Path, name: str, data: bytes = b"data") -> Path:
    path = tmp_path / name
    path.write_bytes(data)
    return path


@pytest.mark.parametrize(
    ("name", "supported"),
    [
        ("a.pdf", True),
        ("a.png", True),
        ("A.PDF", True),
        ("A.PNG", True),
        ("a.txt", False),
        ("noext", False),
        ("a.tar.gz", False),
    ],
)
def test_supported_by_extension(tmp_path: Path, name: str, supported: bool) -> None:
    metadata = get_file_metadata(_write(tmp_path, name))
    assert set(metadata) == KEYS
    assert metadata["is_supported"] is supported
    assert metadata["name"] == name
    assert metadata["path"] == str((tmp_path / name).absolute())


def test_mime_and_size(tmp_path: Path) -> None:
    metadata = get_file_metadata(_write(tmp_path, "a.png", b"12345"))
    assert metadata["mime_type"] == "image/png"
    assert metadata["size_bytes"] == 5
    assert get_file_metadata(_write(tmp_path, "a.zzzunknown"))["mime_type"] is None


def test_timestamps_are_utc_iso(tmp_path: Path) -> None:
    metadata = get_file_metadata(_write(tmp_path, "a.pdf"))
    modified = metadata["modified_at"]
    assert isinstance(modified, str)
    assert dt.fromisoformat(modified).utcoffset() == timedelta(0)
    created = metadata["created_at"]
    assert created is None or dt.fromisoformat(str(created)).utcoffset() == timedelta(0)


def test_directory_and_missing(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Not a regular file"):
        get_file_metadata(tmp_path)
    with pytest.raises(FileNotFoundError):
        get_file_metadata(tmp_path / "missing.pdf")


def test_symlink_is_followed(tmp_path: Path) -> None:
    target = _write(tmp_path, "target.pdf")
    link = tmp_path / "link.pdf"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("symlinks need extra privilege on this host")
    assert get_file_metadata(link)["size_bytes"] == 4


@pytest.mark.parametrize("bad_size", [-1, 1.5])
def test_invalid_size(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, bad_size: float
) -> None:
    path = _write(tmp_path, "a.pdf")
    real = os.stat(path)
    fake = SimpleNamespace(
        st_mode=real.st_mode, st_size=bad_size, st_mtime=real.st_mtime
    )
    monkeypatch.setattr(Path, "stat", lambda self, **_: fake)
    with pytest.raises(ValueError, match="non-negative integer"):
        get_file_metadata(path)


def _cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "document_intelligence_ai.file_metadata", *args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_output_is_byte_compatible(tmp_path: Path) -> None:
    path = _write(tmp_path, "a.pdf", PDF_BYTES)
    result = _cli(str(path))
    assert result.returncode == 0
    assert result.stdout == json.dumps(get_file_metadata(path), indent=2) + "\n"
    assert set(json.loads(result.stdout)) == KEYS


def test_cli_errors(tmp_path: Path) -> None:
    for target in (tmp_path / "missing.pdf", tmp_path):
        result = _cli(str(target))
        assert result.returncode == 1
        assert result.stdout == ""
        assert "file_metadata" in result.stderr or "python" in result.stderr
    assert _cli("--help").returncode == 0
    assert _cli().returncode == 2


def test_cli_main_in_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "a.png", PNG_BYTES)
    monkeypatch.setattr(sys, "argv", ["prog", str(path)])
    file_metadata.main()
    assert json.loads(capsys.readouterr().out)["is_supported"] is True


@pytest.mark.parametrize(
    ("head", "expected"),
    [
        (PDF_BYTES, "pdf"),
        (PNG_BYTES, "png"),
        (b"%PDF", None),
        (b"\x89PNG\r\n", None),
        (b"", None),
        (b"hello world", None),
    ],
)
def test_sniff_file_type(head: bytes, expected: str | None) -> None:
    assert sniff_file_type(head) == expected


def test_extract_metadata_is_content_based(tmp_path: Path) -> None:
    text_as_pdf = _write(tmp_path, "x.pdf", b"just text")
    metadata = extract_metadata(text_as_pdf, display_name="report.PDF")
    assert metadata.name == "report.PDF"
    assert metadata.extension == ".PDF"
    assert metadata.is_supported is False
    assert metadata.mime_type is None
    assert metadata.created_at is None
    assert "path" not in metadata.model_dump()

    png = extract_metadata(_write(tmp_path, "blob", PNG_BYTES))
    assert (png.name, png.mime_type, png.is_supported) == ("blob", "image/png", True)
    assert png.size_bytes == len(PNG_BYTES)
    assert png.modified_at.utcoffset() == timedelta(0)


def test_extract_metadata_empty_and_directory(tmp_path: Path) -> None:
    assert extract_metadata(_write(tmp_path, "e.pdf", b"")).is_supported is False
    with pytest.raises(ValueError):
        extract_metadata(tmp_path)
