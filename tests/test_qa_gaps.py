"""QA additions (20261225-sprint1-upload-api): gaps found in the CS-010 test plan."""

import ast
import importlib.metadata
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from document_intelligence_ai import upload_storage
from document_intelligence_ai.api import uploads
from document_intelligence_ai.api.app import create_app
from document_intelligence_ai.config import Settings
from document_intelligence_ai.file_metadata import get_file_metadata
from document_intelligence_ai.schemas import ProblemDetails

from .conftest import METADATA_URL, PDF_BYTES, PNG_BYTES, LogCapture

LEAKY_MESSAGE = "failed reading C:/srv/private/upload-QA-MARKER"


def _dir_empty(upload_dir: Path) -> bool:
    return not upload_dir.exists() or list(upload_dir.iterdir()) == []


def test_unexpected_processing_error_is_500_and_cleans_up(
    client: TestClient,
    logs: LogCapture,
    upload_dir: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """CS-010 cleanup: temp dir empty after a forced exception; CS-007 500 shape."""

    def explode(*_: object, **__: object) -> None:
        raise RuntimeError(LEAKY_MESSAGE)

    monkeypatch.setattr(uploads, "upload_metadata", explode)
    response = client.post(
        METADATA_URL, files={"file": ("ok.pdf", PDF_BYTES, "application/pdf")}
    )
    assert response.status_code == 500
    assert response.headers["content-type"] == "application/problem+json"
    problem = ProblemDetails.model_validate(response.json())
    assert problem.code.value == "internal_error"
    assert problem.correlation_id == response.headers["x-correlation-id"]
    assert "QA-MARKER" not in response.text and "QA-MARKER" not in logs.text
    assert any(r.get("error_type") == "RuntimeError" for r in logs.records)
    assert _dir_empty(upload_dir)


def test_failed_upload_with_cleanup_failure_keeps_original_error(
    app: FastAPI,
    client: TestClient,
    logs: LogCapture,
    upload_dir: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """CS-010: a cleanup failure never masks the original error (API level)."""

    def failing_unlink(path: object) -> None:
        raise PermissionError(f"cannot remove {path}")

    monkeypatch.setattr(upload_storage.os, "unlink", failing_unlink)
    response = client.post(
        METADATA_URL, files={"file": ("x.pdf", PNG_BYTES, "application/pdf")}
    )
    monkeypatch.undo()
    assert response.status_code == 422
    assert response.json()["code"] == "invalid_file"
    assert [r["message"] for r in logs.records].count("upload_cleanup_failed") == 1
    assert app.state.upload_store.sweep(-1) == 1
    assert _dir_empty(upload_dir)


def test_concurrent_requests_keep_their_own_correlation_id(
    client: TestClient,
) -> None:
    """CS-007/NFR-007.1: no correlation id bleed between parallel requests."""

    def one(index: int) -> tuple[str, str, str]:
        cid = f"qa-cid-{index}"
        ok = index % 2 == 0
        data, ctype = (PDF_BYTES, "application/pdf") if ok else (b"no", "image/png")
        response = client.post(
            METADATA_URL,
            headers={"X-Correlation-ID": cid},
            files={"file": ("x.pdf" if ok else "x.png", data, ctype)},
        )
        body_cid = "" if ok else response.json()["correlation_id"]
        return cid, response.headers["x-correlation-id"], body_cid or cid

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(one, range(32)))
    for sent, header, body in results:
        assert sent == header == body


@pytest.mark.parametrize(
    ("name", "data", "content_type"),
    [
        ("x.pdf", PDF_BYTES, "application/pdf; charset=binary"),
        ("x.png", PNG_BYTES, "IMAGE/PNG"),
    ],
)
def test_declared_mime_parameters_and_case_accepted(
    client: TestClient, name: str, data: bytes, content_type: str
) -> None:
    """CS-010 layer 2: media type compared without parameters, case-insensitive."""
    response = client.post(METADATA_URL, files={"file": (name, data, content_type)})
    assert response.status_code == 200


def test_body_limit_applies_when_served_under_root_path(tmp_path: Path) -> None:
    """ADR-009/010: the early body cap must bound parser buffering regardless of
    deployment prefix. uvicorn --root-path sets scope path = root_path + path."""
    app = create_app(Settings(upload_tmp_dir=tmp_path / "rp", max_upload_bytes=1000))
    calls: list[int] = []
    with TestClient(app, root_path="/svc") as client:
        store = app.state.upload_store
        original = store.save

        def spy(stream: object, max_bytes: int) -> object:
            calls.append(max_bytes)
            return original(stream, max_bytes)

        store.save = spy
        response = client.post(
            "/svc" + METADATA_URL,
            files={"file": ("x.pdf", PDF_BYTES + b"x" * 200_000, "application/pdf")},
        )
    assert response.status_code == 413
    assert calls == [], "body reached the route: middleware cap was bypassed"


# --- legacy criteria that were asserted weakly or not at all ------------------


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args], capture_output=True, text=True, check=False
    )


def test_fr001_main_returns_none_and_script_is_registered() -> None:
    """FR-001.1 AC-1 (returns None), FR-001.2 AC-1 (console script registered)."""
    code = "from document_intelligence_ai import main; print(main() is None)"
    result = _run("-c", code)
    assert result.stdout == "Hello from document-intelligence-ai!\nTrue\n"
    scripts = importlib.metadata.entry_points(group="console_scripts")
    entry = next(e for e in scripts if e.name == "document-intelligence-ai")
    assert entry.value == "document_intelligence_ai:main"


def test_fr002_3_module_output_is_dict_repr_with_four_keys() -> None:
    """FR-002.3 AC-1."""
    result = _run("-m", "document_intelligence_ai.main")
    assert result.returncode == 0
    info = ast.literal_eval(result.stdout.strip())
    assert set(info) == {"service", "version", "status", "timestamp"}


def test_fr003_2_extension_values(tmp_path: Path) -> None:
    """FR-003.2 AC-1 (`.PDF` kept), AC-2 (no extension is ""), AC-3 (`.gz`)."""
    for name, extension in (("A.PDF", ".PDF"), ("noext", ""), ("a.tar.gz", ".gz")):
        (tmp_path / name).write_bytes(b"data")
        assert get_file_metadata(tmp_path / name)["extension"] == extension


def test_fr004_cli_error_and_usage_messages(tmp_path: Path) -> None:
    """FR-004.2 AC-1/AC-2, FR-004.3 AC-1/AC-2."""
    cli = ("-m", "document_intelligence_ai.file_metadata")
    missing = _run(*cli, str(tmp_path / "missing.pdf"))
    assert (missing.returncode, missing.stdout) == (1, "")
    assert missing.stderr.startswith("file_metadata.py: ")
    directory = _run(*cli, str(tmp_path))
    assert directory.returncode == 1 and "Not a regular file" in directory.stderr
    help_ = _run(*cli, "--help")
    assert help_.returncode == 0 and "file_path" in help_.stdout
    usage = _run(*cli)
    assert usage.returncode == 2 and usage.stderr.startswith("usage:")
