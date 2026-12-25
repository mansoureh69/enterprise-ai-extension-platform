"""CS-005 schemas, CS-007 domain errors, CS-008 settings, layer rules."""

import ast
from pathlib import Path

import pytest
from pydantic import ValidationError

from document_intelligence_ai.config import ConfigError, Settings, load_settings
from document_intelligence_ai.errors import (
    DocumentError,
    FileTooLarge,
    InvalidFile,
    UnsupportedFileType,
)
from document_intelligence_ai.schemas import ErrorCode, FileMetadata, ProblemDetails

PACKAGE = Path(__file__).resolve().parents[1] / "src" / "document_intelligence_ai"
VALID = {
    "name": "a.pdf",
    "extension": ".pdf",
    "size_bytes": 3,
    "is_supported": True,
    "mime_type": "application/pdf",
    "created_at": None,
    "modified_at": "2026-12-25T10:00:00+00:00",
}


def test_file_metadata_round_trip() -> None:
    model = FileMetadata.model_validate(VALID)
    again = FileMetadata.model_validate_json(model.model_dump_json())
    assert again == model
    assert model.model_dump(mode="json")["modified_at"] == "2026-12-25T10:00:00Z"


@pytest.mark.parametrize(
    "change",
    [
        {"size_bytes": -1},
        {"modified_at": "yesterday"},
        {"path": "/tmp/x"},
    ],
)
def test_file_metadata_rejects(change: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        FileMetadata.model_validate({**VALID, **change})


def test_file_metadata_is_frozen() -> None:
    model = FileMetadata.model_validate(VALID)
    with pytest.raises(ValidationError):
        model.name = "other"  # type: ignore[misc]


def test_error_code_closed_set() -> None:
    assert {code.value for code in ErrorCode} == {
        "file_too_large",
        "unsupported_file_type",
        "invalid_file",
        "validation_error",
        "internal_error",
    }


def test_problem_details_defaults_and_forbid() -> None:
    problem = ProblemDetails(
        title="t",
        status=400,
        detail="d",
        code=ErrorCode.invalid_file,
        correlation_id="c",
    )
    assert problem.type == "about:blank"
    assert problem.instance is None
    with pytest.raises(ValidationError):
        ProblemDetails.model_validate({**problem.model_dump(), "trace": "x"})


@pytest.mark.parametrize(
    ("error", "status", "code"),
    [
        (UnsupportedFileType, 415, ErrorCode.unsupported_file_type),
        (FileTooLarge, 413, ErrorCode.file_too_large),
        (InvalidFile, 422, ErrorCode.invalid_file),
    ],
)
def test_domain_errors(
    error: type[DocumentError], status: int, code: ErrorCode
) -> None:
    instance = error()
    assert isinstance(instance, ValueError)
    assert (instance.http_status, instance.code) == (status, code)
    assert str(instance) == instance.detail


def test_settings_defaults() -> None:
    settings = load_settings({})
    assert settings == Settings()
    assert settings.max_upload_bytes == 20 * 1024 * 1024
    assert settings.upload_ttl_seconds == 900
    assert settings.sweep_interval_seconds == 300
    assert settings.docs_enabled is False
    assert settings.upload_tmp_dir is None
    assert settings.log_level == "INFO"


def test_settings_from_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("DOCINTEL_MAX_UPLOAD_BYTES", "123")
    monkeypatch.setenv("DOCINTEL_UPLOAD_TMP_DIR", str(tmp_path))
    monkeypatch.setenv("DOCINTEL_LOG_LEVEL", "debug")
    monkeypatch.setenv("DOCINTEL_DOCS_ENABLED", "true")
    monkeypatch.setenv("UNRELATED_VARIABLE", "ignored")
    settings = load_settings()
    assert settings.max_upload_bytes == 123
    assert settings.upload_tmp_dir == tmp_path
    assert settings.log_level == "DEBUG"
    assert settings.docs_enabled is True


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("DOCINTEL_MAX_UPLOAD_BYTES", "0"),
        ("DOCINTEL_MAX_UPLOAD_BYTES", "abc"),
        ("DOCINTEL_UPLOAD_TTL_SECONDS", "-5"),
        ("DOCINTEL_LOG_LEVEL", "LOUD"),
    ],
)
def test_settings_invalid(name: str, value: str) -> None:
    with pytest.raises(ConfigError) as info:
        load_settings({name: value})
    assert name in str(info.value)
    assert value not in str(info.value)


def test_settings_immutable() -> None:
    with pytest.raises(ValidationError):
        Settings().max_upload_bytes = 5  # type: ignore[misc]


def _imports(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


@pytest.mark.parametrize(
    "module",
    [
        "main.py",
        "file_metadata.py",
        "schemas.py",
        "errors.py",
        "config.py",
        "logging_config.py",
        "upload_storage.py",
    ],
)
def test_core_never_imports_framework_or_api(module: str) -> None:
    for name in _imports(PACKAGE / module):
        assert not name.startswith(
            ("fastapi", "starlette", "document_intelligence_ai.api")
        )


@pytest.mark.parametrize("module", ["routes.py", "uploads.py"])
def test_routes_do_not_know_the_store_implementation(module: str) -> None:
    assert "TempDirUploadStore" not in (PACKAGE / "api" / module).read_text("utf-8")
