"""Local application configuration for AAPP-MART."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from dotenv import dotenv_values
from pydantic import BaseModel, ConfigDict, Field, ValidationError

LogLevel = Literal["critical", "error", "warning", "info", "debug"]


class Settings(BaseModel):
    """Validated local application settings."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
    )

    host: str = Field(default="127.0.0.1", min_length=1)
    port: int = Field(default=8000, ge=1, le=65535)
    reload: bool = False
    log_level: LogLevel = "info"


class ConfigurationError(ValueError):
    """Raised when local application configuration is invalid."""


def load_settings(
    env_file: str | Path | None = ".env",
    environ: dict[str, str] | None = None,
) -> Settings:
    """Load and validate settings from an optional dotenv file and environment.

    Explicit environment values take precedence over dotenv values.
    Missing values use the Settings defaults.
    """
    environment = dict(os.environ if environ is None else environ)

    values: dict[str, object] = {}

    if env_file is not None:
        path = Path(env_file)

        if path.exists():
            values.update(
                {
                    key.removeprefix("AAPP_MART_").lower(): value
                    for key, value in dotenv_values(path).items()
                    if (
                        key.startswith("AAPP_MART_")
                        and value is not None
                    )
                }
            )

    values.update(
        {
            key.removeprefix("AAPP_MART_").lower(): value
            for key, value in environment.items()
            if key.startswith("AAPP_MART_")
        }
    )

    try:
        return Settings.model_validate(values)

    except ValidationError as exc:
        raise ConfigurationError(
            "Invalid AAPP-MART configuration."
        ) from exc


__all__ = [
    "ConfigurationError",
    "LogLevel",
    "Settings",
    "load_settings",
]
