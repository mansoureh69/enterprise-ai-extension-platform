"""FR-001 console entry, FR-002 service info, CS-002 version source."""

import importlib.metadata
import subprocess
import sys
import tomllib
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from document_intelligence_ai.main import (
    VERSION_FALLBACK,
    get_service_info,
    get_version,
)
from document_intelligence_ai.schemas import ServiceInfo

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


def test_console_main_prints_greeting() -> None:
    # Subprocess: the `main` submodule shadows the package-level `main()` once
    # imported, exactly as the console script never does.
    result = subprocess.run(
        [sys.executable, "-c", "from document_intelligence_ai import main; main()"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout == "Hello from document-intelligence-ai!\n"


def test_service_info_contract() -> None:
    before = datetime.now(UTC)
    info = get_service_info()
    after = datetime.now(UTC)
    assert set(info) == {"service", "version", "status", "timestamp"}
    assert info["service"] == "Document Intelligence"
    assert info["status"] == "running"
    timestamp = datetime.fromisoformat(info["timestamp"])
    assert timestamp.utcoffset() == timedelta(0)
    assert before <= timestamp <= after
    ServiceInfo.model_validate(info)


def test_version_matches_pyproject() -> None:
    expected = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"][
        "version"
    ]
    assert get_version() == expected
    assert get_service_info()["version"] == expected


def test_version_fallback_when_not_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    def missing(name: str) -> str:
        raise importlib.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(importlib.metadata, "version", missing)
    get_version.cache_clear()
    try:
        assert get_version() == VERSION_FALLBACK == "0.0.0+unknown"
    finally:
        get_version.cache_clear()


def test_main_module_runs() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "document_intelligence_ai.main"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "Document Intelligence" in result.stdout
