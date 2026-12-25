"""Pure ASGI middleware: correlation id + request log, and request body limit."""

import re
import time
import uuid
from collections.abc import Collection

from starlette.responses import Response
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from document_intelligence_ai.api.errors import (
    document_error_response,
    internal_error_response,
    log_unhandled,
)
from document_intelligence_ai.errors import FileTooLarge
from document_intelligence_ai.logging_config import correlation_id_var, get_logger

CORRELATION_HEADER = b"x-correlation-id"
_VALID_CORRELATION_ID = re.compile(r"[A-Za-z0-9._-]{1,64}")
# Room for multipart boundaries and part headers on top of the file cap.
MULTIPART_OVERHEAD_BYTES = 64 * 1024

request_logger = get_logger("request")


def _header(scope: Scope, name: bytes) -> bytes | None:
    for key, value in scope["headers"]:
        if key == name:
            return value
    return None


def resolve_correlation_id(raw: bytes | None) -> str:
    """Accept a well-formed inbound id, otherwise generate a new one."""
    if raw is not None:
        value = raw.decode("latin-1")
        if _VALID_CORRELATION_ID.fullmatch(value):
            return value
    return uuid.uuid4().hex


# Scope key a middleware may set to name the route when routing never ran.
ROUTE_HINT_KEY = "docintel.route"


def route_path(scope: Scope) -> str:
    """Request path without the deployment prefix (`root_path`), as routed."""
    path: str = scope["path"]
    root: str = scope.get("root_path", "")
    return path[len(root) :] if root and path.startswith(root) else path


class CorrelationIdMiddleware:
    """Outermost user middleware (Starlette's ServerErrorMiddleware still wraps
    it): id on every response, one request log line, and a problem+json 500 for
    anything unhandled (logged by class name only)."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        correlation_id = resolve_correlation_id(_header(scope, CORRELATION_HEADER))
        token = correlation_id_var.set(correlation_id)
        started_at = time.perf_counter()
        status = 500
        response_started = False

        async def send_with_id(message: Message) -> None:
            nonlocal status, response_started
            if message["type"] == "http.response.start":
                response_started = True
                status = message["status"]
                headers = [
                    (key, value)
                    for key, value in message.get("headers", [])
                    if key.lower() != CORRELATION_HEADER
                ]
                headers.append((CORRELATION_HEADER, correlation_id.encode("ascii")))
                message = {**message, "headers": headers}
            await send(message)

        try:
            await self.app(scope, receive, send_with_id)
        except Exception as exc:
            log_unhandled(exc)
            if response_started:
                status = 500  # the client got a truncated response
            else:
                await internal_error_response()(scope, receive, send_with_id)
        finally:
            route = getattr(scope.get("route"), "path", None) or scope.get(
                ROUTE_HINT_KEY
            )
            request_logger.info(
                "request",
                extra={
                    "correlation_id": correlation_id,
                    "method": scope["method"],
                    "route": route if isinstance(route, str) else "unmatched",
                    "status": status,
                    "duration_ms": round((time.perf_counter() - started_at) * 1000, 3),
                },
            )
            correlation_id_var.reset(token)


class _BodyTooLarge(Exception):
    pass


class BodyLimitMiddleware:
    """Bound every HTTP request body (no route accepts more than one upload):
    early Content-Length check plus a streaming byte count, independent of the
    path or deployment prefix. Overflow answers RFC 9457 413 `file_too_large`.

    `known_paths` only labels the request log line of an early 413."""

    def __init__(
        self, app: ASGIApp, *, max_body_bytes: int, known_paths: Collection[str] = ()
    ) -> None:
        self.app = app
        self.max_body_bytes = max_body_bytes
        self.known_paths = frozenset(known_paths)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        declared = _header(scope, b"content-length")
        if declared is not None and declared.isdigit():
            if int(declared) > self.max_body_bytes:
                path = route_path(scope)
                if path in self.known_paths:
                    scope[ROUTE_HINT_KEY] = path
                await _too_large()(scope, receive, send)
                return

        received = 0
        exceeded = False
        response_started = False

        async def limited_receive() -> Message:
            nonlocal received, exceeded
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > self.max_body_bytes:
                    exceeded = True
                    raise _BodyTooLarge
            return message

        async def guarded_send(message: Message) -> None:
            nonlocal response_started
            if exceeded:
                return  # the app's reaction to the overflow is replaced by our 413
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, limited_receive, guarded_send)
        except Exception:
            if not exceeded:
                raise
        if exceeded and not response_started:
            await _too_large()(scope, receive, send)


def _too_large() -> Response:
    return document_error_response(FileTooLarge())
