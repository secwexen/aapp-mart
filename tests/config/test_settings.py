"""Tests for local AAPP-MART configuration."""

from pathlib import Path

import pytest

from aapp_mart.config import ConfigurationError, Settings, load_settings


def test_load_settings_uses_default_values() -> None:
    """Verify default configuration values."""
    settings = load_settings(env_file=None, environ={})

    assert settings.host == "127.0.0.1"
    assert settings.port == 8000
    assert settings.reload is False
    assert settings.log_level == "info"


def test_load_settings_reads_environment_variables() -> None:
    """Verify configuration can be loaded from environment variables."""
    settings = load_settings(
        env_file=None,
        environ={
            "AAPP_MART_HOST": "0.0.0.0",
            "AAPP_MART_PORT": "9000",
            "AAPP_MART_RELOAD": "true",
            "AAPP_MART_LOG_LEVEL": "debug",
        },
    )

    assert settings.host == "0.0.0.0"
    assert settings.port == 9000
    assert settings.reload is True
    assert settings.log_level == "debug"


def test_environment_variables_override_dotenv_file(
    tmp_path: Path,
) -> None:
    """Verify environment variables take precedence over dotenv values."""
    env_file = tmp_path / ".env"
    env_content = "\n".join(
        [
            "AAPP_MART_HOST=127.0.0.1",
            "AAPP_MART_PORT=8000",
        ]
    )

    env_file.write_text(
        env_content,
        encoding="utf-8",
    )

    settings = load_settings(
        env_file=env_file,
        environ={
            "AAPP_MART_HOST": "0.0.0.0",
            "AAPP_MART_PORT": "9000",
        },
    )

    assert settings.host == "0.0.0.0"
    assert settings.port == 9000


def test_load_settings_rejects_invalid_port() -> None:
    """Verify invalid port values raise ConfigurationError."""
    with pytest.raises(ConfigurationError):
        load_settings(
            env_file=None,
            environ={"AAPP_MART_PORT": "70000"},
        )


def test_load_settings_rejects_invalid_log_level() -> None:
    """Verify unsupported log levels raise ConfigurationError."""
    with pytest.raises(ConfigurationError):
        load_settings(
            env_file=None,
            environ={"AAPP_MART_LOG_LEVEL": "verbose"},
        )


def test_load_settings_rejects_empty_host() -> None:
    """Verify an empty host value is rejected."""
    with pytest.raises(ConfigurationError):
        load_settings(
            env_file=None,
            environ={"AAPP_MART_HOST": "   "},
        )


def test_load_settings_rejects_unknown_configuration() -> None:
    """Verify unknown AAPP-MART configuration keys are rejected."""
    with pytest.raises(ConfigurationError):
        load_settings(
            env_file=None,
            environ={"AAPP_MART_UNKNOWN": "value"},
        )


def test_settings_are_immutable() -> None:
    """Verify validated settings cannot be modified."""
    settings = Settings()

    with pytest.raises(Exception):
        settings.port = 9000


__all__ = [
    "test_load_settings_uses_default_values",
    "test_load_settings_reads_environment_variables",
    "test_environment_variables_override_dotenv_file",
    "test_load_settings_rejects_invalid_port",
    "test_load_settings_rejects_invalid_log_level",
    "test_load_settings_rejects_empty_host",
    "test_load_settings_rejects_unknown_configuration",
    "test_settings_are_immutable",
]
