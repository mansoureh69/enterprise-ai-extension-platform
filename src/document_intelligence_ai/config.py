"""Environment-driven settings (DOCINTEL_* variables), validated once at startup."""

import os
from collections.abc import Mapping
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

ENV_PREFIX = "DOCINTEL_"
MAX_UPLOAD_BYTES_LIMIT = 512 * 1024 * 1024


class ConfigError(ValueError):
    """Invalid configuration. The message names variables, never their values."""


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    max_upload_bytes: int = Field(
        default=20 * 1024 * 1024, ge=1, le=MAX_UPLOAD_BYTES_LIMIT
    )
    upload_tmp_dir: Path | None = None
    # Below a minute the sweep could delete a file still being processed.
    upload_ttl_seconds: int = Field(default=900, ge=60)
    sweep_interval_seconds: int = Field(default=300, ge=1)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    docs_enabled: bool = False

    @field_validator("upload_tmp_dir")
    @classmethod
    def _absolute_dir(cls, value: Path | None) -> Path | None:
        if value is not None and not value.is_absolute():
            raise ValueError("must be an absolute path")
        return value


def load_settings(env: Mapping[str, str] = os.environ) -> Settings:
    """Build Settings from DOCINTEL_* variables; empty values count as unset."""
    values: dict[str, str] = {}
    for field in Settings.model_fields:
        raw = env.get(ENV_PREFIX + field.upper())
        if raw:
            values[field] = raw.upper() if field == "log_level" else raw
    try:
        return Settings.model_validate(values)
    except ValidationError as error:
        names = sorted({ENV_PREFIX + str(e["loc"][0]).upper() for e in error.errors()})
        raise ConfigError(f"Invalid configuration: {', '.join(names)}") from None
