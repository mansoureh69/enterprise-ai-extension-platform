"""CS-006 health probes, factory behaviour, docs toggle and OpenAPI snapshot."""

import json
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from document_intelligence_ai.api.app import create_app
from document_intelligence_ai.config import Settings
from document_intelligence_ai.main import get_version
from document_intelligence_ai.schemas import ErrorCode, ProblemDetails

from .conftest import METADATA_URL, PDF_BYTES

SNAPSHOT = Path(__file__).parent / "snapshots" / "openapi.json"


def test_live(client: TestClient) -> None:
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": get_version()}


def test_ready_toggles(client: TestClient) -> None:
    assert client.get("/health/ready").json()["status"] == "ready"
    client.app.state.ready = False  # type: ignore[attr-defined]
    response = client.get("/health/ready")
    assert response.status_code == 503
    assert response.headers["content-type"] == "application/problem+json"
    problem = ProblemDetails.model_validate(response.json())
    assert problem.code == ErrorCode.internal_error
    assert problem.correlation_id == response.headers["x-correlation-id"]


def test_not_ready_before_startup(tmp_path: Path) -> None:
    app = create_app(Settings(upload_tmp_dir=tmp_path))
    assert TestClient(app).get("/health/ready").status_code == 503


def test_versioned_health_does_not_exist(client: TestClient) -> None:
    assert client.get("/api/v1/health/live").status_code == 404
    assert client.get("/api/v1/health/ready").status_code == 404


def test_startup_sweeps_expired_files(tmp_path: Path) -> None:
    import os
    import time

    from document_intelligence_ai.upload_storage import FILE_PREFIX

    tmp_path.joinpath(f"{FILE_PREFIX}stale").write_bytes(b"x")
    old = time.time() - 10_000
    os.utime(tmp_path / f"{FILE_PREFIX}stale", (old, old))
    tmp_path.joinpath(f"{FILE_PREFIX}fresh").write_bytes(b"x")
    with TestClient(create_app(Settings(upload_tmp_dir=tmp_path))):
        names = sorted(p.name for p in tmp_path.iterdir())
    assert names == [f"{FILE_PREFIX}fresh"]


def test_apps_with_different_settings_do_not_interfere(tmp_path: Path) -> None:
    small = create_app(Settings(upload_tmp_dir=tmp_path / "a", max_upload_bytes=10))
    large = create_app(Settings(upload_tmp_dir=tmp_path / "b"))
    files = {"file": ("x.pdf", PDF_BYTES, "application/pdf")}
    with TestClient(small) as small_client, TestClient(large) as large_client:
        assert small_client.post(METADATA_URL, files=files).status_code == 413
        assert large_client.post(METADATA_URL, files=files).status_code == 200


def test_docs_disabled_by_default(client: TestClient) -> None:
    assert client.get("/docs").status_code == 404
    assert client.get("/redoc").status_code == 404
    assert client.get("/openapi.json").status_code == 200


def test_docs_enabled(tmp_path: Path) -> None:
    app = create_app(Settings(upload_tmp_dir=tmp_path, docs_enabled=True))
    with TestClient(app) as client:
        assert client.get("/docs").status_code == 200
        assert client.get("/redoc").status_code == 200


def _schema(client: TestClient) -> dict[str, Any]:
    schema = client.get("/openapi.json").json()
    schema["info"].pop("version")  # release-specific, not part of the contract
    return schema


def test_openapi_paths_and_error_media_type(client: TestClient) -> None:
    schema = _schema(client)
    assert {METADATA_URL, "/health/live", "/health/ready"} <= set(schema["paths"])
    responses = schema["paths"][METADATA_URL]["post"]["responses"]
    assert set(responses) == {"200", "400", "413", "415", "422", "500"}
    for status in ("400", "413", "415", "422", "500"):
        assert list(responses[status]["content"]) == ["application/problem+json"]
    assert list(responses["200"]["content"]) == ["application/json"]
    assert "path" not in schema["components"]["schemas"]["FileMetadata"]["properties"]


def test_openapi_matches_snapshot(client: TestClient) -> None:
    expected = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert _schema(client) == expected, (
        "OpenAPI contract changed; review and regenerate tests/snapshots/openapi.json"
    )
