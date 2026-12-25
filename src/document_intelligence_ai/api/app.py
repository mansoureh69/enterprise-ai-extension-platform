"""Composition root: `uvicorn document_intelligence_ai.api.app:create_app --factory`.

The only module that knows the concrete `TempDirUploadStore`.
"""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from typing import Any

from fastapi import FastAPI

from document_intelligence_ai.api import health, routes
from document_intelligence_ai.api.errors import (
    PROBLEM_JSON,
    log_unhandled,
    register_exception_handlers,
)
from document_intelligence_ai.api.middleware import (
    MULTIPART_OVERHEAD_BYTES,
    BodyLimitMiddleware,
    CorrelationIdMiddleware,
)
from document_intelligence_ai.config import Settings, load_settings
from document_intelligence_ai.logging_config import configure_logging
from document_intelligence_ai.main import get_version
from document_intelligence_ai.upload_storage import TempDirUploadStore


async def _sweep_periodically(store: TempDirUploadStore, settings: Settings) -> None:
    while True:
        await asyncio.sleep(settings.sweep_interval_seconds)
        try:
            await asyncio.to_thread(store.sweep, settings.upload_ttl_seconds)
        except Exception as exc:
            log_unhandled(exc)


def _problem_json_error_media_types(schema: dict[str, Any]) -> None:
    """Our 4xx/5xx bodies are application/problem+json; FastAPI documents
    declared response models as application/json, so rename them."""
    for path_item in schema.get("paths", {}).values():
        for operation in path_item.values():
            for status, response in operation.get("responses", {}).items():
                content = response.get("content", {})
                if status[:1] in {"4", "5"} and "application/json" in content:
                    content[PROBLEM_JSON] = content.pop("application/json")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    store = TempDirUploadStore(settings.upload_tmp_dir)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        configure_logging(settings.log_level)
        store.ensure_directory()
        await asyncio.to_thread(store.sweep, settings.upload_ttl_seconds)
        sweeper = asyncio.create_task(_sweep_periodically(store, settings))
        app.state.ready = True
        try:
            yield
        finally:
            app.state.ready = False
            sweeper.cancel()
            with suppress(asyncio.CancelledError):
                await sweeper

    app = FastAPI(
        title="Document Intelligence",
        version=get_version(),
        lifespan=lifespan,
        docs_url="/docs" if settings.docs_enabled else None,
        redoc_url="/redoc" if settings.docs_enabled else None,
    )
    app.state.settings = settings
    app.state.upload_store = store
    app.state.ready = False

    app.include_router(health.router)
    app.include_router(routes.router)
    register_exception_handlers(app)
    # add_middleware prepends: the last added is the outermost.
    app.add_middleware(
        BodyLimitMiddleware,
        max_body_bytes=settings.max_upload_bytes + MULTIPART_OVERHEAD_BYTES,
        known_paths=[routes.METADATA_PATH],
    )
    app.add_middleware(CorrelationIdMiddleware)

    build_openapi = app.openapi

    def openapi() -> dict[str, Any]:
        if app.openapi_schema is None:
            _problem_json_error_media_types(build_openapi())
        return app.openapi_schema or {}

    app.openapi = openapi
    return app
