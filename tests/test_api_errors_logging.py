"""CS-007 error matrix and correlation id, CS-009 request logs and leak test."""

import json
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import Response

from document_intelligence_ai.api import errors as api_errors
from document_intelligence_ai.api.middleware import resolve_correlation_id
from document_intelligence_ai.schemas import ErrorCode, ProblemDetails

from .conftest import METADATA_URL, PDF_BYTES, PNG_BYTES, LogCapture

CODES = {code.value for code in ErrorCode}
REQUEST_LINE_KEYS = {
    "timestamp",
    "level",
    "logger",
    "message",
    "correlation_id",
    "method",
    "route",
    "status",
    "duration_ms",
}
SECRET = "SECRET-TOKEN-9f8e7d"
BODY_MARKER = b"BODY-MARKER-c0ffee"
FILENAME = "secret-resume-MARKER.pdf"
BOOM_MESSAGE = "boom at /srv/private/secret-path.txt"


@pytest.fixture
def boom_app(app: FastAPI) -> FastAPI:
    @app.get("/test-only/boom")
    def boom() -> None:  # test-only route forcing an unhandled exception
        raise RuntimeError(BOOM_MESSAGE)

    return app


@pytest.fixture
def boom_client(boom_app: FastAPI, client: TestClient) -> TestClient:
    return client


def _assert_problem(response: Response, status: int, tmp_path: Path) -> ProblemDetails:
    assert response.status_code == status
    assert response.headers["content-type"] == "application/problem+json"
    problem = ProblemDetails.model_validate(response.json())
    assert problem.status == status
    assert problem.code.value in CODES
    assert problem.correlation_id == response.headers["x-correlation-id"]
    for forbidden in ("Traceback", str(tmp_path), "document_intelligence_ai", 'File "'):
        assert forbidden not in response.text
    return problem


@pytest.mark.parametrize(
    ("method", "url", "kwargs", "status", "code"),
    [
        ("GET", "/no/such/route", {}, 404, "validation_error"),
        ("GET", METADATA_URL, {}, 405, "validation_error"),
        (
            "POST",
            METADATA_URL,
            {
                "files": {
                    "file": ("x.pdf", PDF_BYTES + b"x" * 100_000, "application/pdf")
                }
            },
            413,
            "file_too_large",
        ),
        (
            "POST",
            METADATA_URL,
            {"files": {"file": ("x.gif", b"GIF89a", "image/gif")}},
            415,
            "unsupported_file_type",
        ),
        (
            "POST",
            METADATA_URL,
            {"files": {"file": ("x.pdf", PNG_BYTES, "application/pdf")}},
            422,
            "invalid_file",
        ),
        ("POST", METADATA_URL, {"data": {"x": SECRET}}, 422, "validation_error"),
        ("GET", "/test-only/boom", {}, 500, "internal_error"),
    ],
)
def test_error_matrix(
    boom_client: TestClient,
    tmp_path: Path,
    method: str,
    url: str,
    kwargs: dict[str, object],
    status: int,
    code: str,
) -> None:
    response = boom_client.request(method, url, **kwargs)  # type: ignore[arg-type]
    problem = _assert_problem(response, status, tmp_path)
    assert problem.code.value == code
    assert SECRET not in response.text
    assert BOOM_MESSAGE not in response.text and "RuntimeError" not in response.text


def test_405_keeps_allow_header(client: TestClient) -> None:
    assert "POST" in client.get(METADATA_URL).headers["allow"]


def test_handler_failure_falls_back_to_hard_coded_500(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def broken(**_: object) -> None:
        raise RuntimeError("model construction failed")

    monkeypatch.setattr(api_errors, "ProblemDetails", broken)
    response = client.get("/no/such/route")
    problem = _assert_problem(response, 500, tmp_path)
    assert problem.code == ErrorCode.internal_error
    assert "model construction failed" not in response.text


def test_correlation_id_on_success_and_echoed(client: TestClient) -> None:
    response = client.get("/health/live")
    generated = response.headers["x-correlation-id"]
    assert len(generated) == 32 and generated.isalnum()
    echoed = client.get("/health/live", headers={"X-Correlation-ID": "abc.DEF_123-x"})
    assert echoed.headers["x-correlation-id"] == "abc.DEF_123-x"


@pytest.mark.parametrize(
    "hostile",
    ["a" * 65, "has space", "semi;colon", "<script>", "a/b"],
)
def test_hostile_inbound_id_replaced(client: TestClient, hostile: str) -> None:
    response = client.post(METADATA_URL, headers={"X-Correlation-ID": hostile})
    assert response.headers["x-correlation-id"] != hostile
    assert response.json()["correlation_id"] == response.headers["x-correlation-id"]


@pytest.mark.parametrize(
    "raw", [b"abc\r\nInjected: 1", "é".encode(), b"", b"\x00", b"x" * 1000]
)
def test_resolve_correlation_id_rejects_unsafe(raw: bytes) -> None:
    value = resolve_correlation_id(raw)
    assert value != raw.decode("latin-1")
    assert len(value) == 32


def test_request_log_lines(boom_client: TestClient, logs: LogCapture) -> None:
    boom_client.get("/health/live")
    boom_client.get("/no/such/route")
    boom_client.get("/test-only/boom")
    requests = [r for r in logs.records if r["message"] == "request"]
    assert [(r["route"], r["status"]) for r in requests] == [
        ("/health/live", 200),
        ("unmatched", 404),
        ("/test-only/boom", 500),
    ]
    for record in requests:
        assert set(record) == REQUEST_LINE_KEYS
        assert isinstance(record["duration_ms"], float | int)
    unhandled = [r for r in logs.records if r["message"] == "unhandled_exception"]
    assert len(unhandled) == 1
    assert unhandled[0]["error_type"] == "RuntimeError"
    assert unhandled[0]["correlation_id"] == requests[-1]["correlation_id"]
    assert BOOM_MESSAGE not in logs.text and "Traceback" not in logs.text


def test_no_secret_body_or_filename_in_logs_or_errors(
    boom_client: TestClient, logs: LogCapture
) -> None:
    headers = {"Authorization": f"Bearer {SECRET}", "X-Api-Key": SECRET}
    url = f"{METADATA_URL}?token={SECRET}"
    pdf = PDF_BYTES + BODY_MARKER
    responses = [
        boom_client.post(
            url, headers=headers, files={"file": (FILENAME, pdf, "application/pdf")}
        ),
        boom_client.post(
            url, headers=headers, files={"file": (FILENAME, pdf, "image/png")}
        ),
        boom_client.post(
            url,
            headers=headers,
            files={"file": (FILENAME.replace(".pdf", ".exe"), pdf, "application/pdf")},
        ),
        boom_client.post(
            url,
            headers=headers,
            files={"file": (FILENAME, pdf + b"x" * 100_000, "application/pdf")},
        ),
        boom_client.post(url, headers=headers, data={"file": BODY_MARKER.decode()}),
        boom_client.get(f"/test-only/boom?token={SECRET}", headers=headers),
    ]
    assert [r.status_code for r in responses] == [200, 422, 415, 413, 422, 500]
    error_text = "".join(r.text for r in responses[1:])
    for needle in (SECRET, BODY_MARKER.decode(), FILENAME, "secret-resume"):
        assert needle not in logs.text
        assert needle not in error_text
    assert all(json.loads(line) for line in logs.text.splitlines())
    assert "token=" not in logs.text
