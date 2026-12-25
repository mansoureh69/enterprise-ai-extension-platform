"""Structured JSON logging (ADR-012): allow-listed fields only, no content or names."""

import json
import logging
from contextvars import ContextVar
from datetime import UTC, datetime

LOGGER_NAME = "document_intelligence_ai"

correlation_id_var: ContextVar[str] = ContextVar("correlation_id", default="-")

# Only these record attributes (passed via `extra=`) ever reach the output.
ALLOWED_FIELDS = (
    "correlation_id",
    "method",
    "route",
    "status",
    "duration_ms",
    "error_type",
)


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        try:
            data: dict[str, object] = {
                "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(),
                "level": record.levelname,
                "logger": record.name,
                "message": str(record.msg),
            }
            for field in ALLOWED_FIELDS:
                if field in record.__dict__:
                    data[field] = record.__dict__[field]
            data.setdefault("correlation_id", correlation_id_var.get())
            return json.dumps(data, default=str)
        except Exception:
            return '{"level": "ERROR", "message": "log_format_error"}'


def get_logger(name: str = "") -> logging.Logger:
    return logging.getLogger(f"{LOGGER_NAME}.{name}" if name else LOGGER_NAME)


def configure_logging(level: str = "INFO") -> None:
    """Install one JSON stderr handler on the service logger (idempotent)."""
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logger = get_logger()
    logger.handlers = [handler]
    logger.setLevel(level)
    logger.propagate = False
