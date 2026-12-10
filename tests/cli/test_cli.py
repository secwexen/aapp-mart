"""Tests for the AAPP-MART command-line interface."""

from importlib import import_module

import pytest

from aapp_mart.cli.main import build_parser, main
from aapp_mart.config import ConfigurationError, Settings

cli_module = import_module("aapp_mart.cli.main")


def test_build_parser() -> None:
    """Test command-line parser creation."""
    parser = build_parser()

    assert parser.prog == "aapp-mart"


def test_version_argument(capsys: pytest.CaptureFixture[str]) -> None:
    """Test application version output."""
    result = main(["--version"])

    captured = capsys.readouterr()

    assert result == 0
    assert captured.out.strip() == "0.0.3"


def test_default_execution_displays_help(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Test default CLI execution displays help."""
    result = main([])

    captured = capsys.readouterr()

    assert result == 0
    assert "usage:" in captured.out
    assert "--version" in captured.out
    assert "--check-config" in captured.out


def test_check_config_with_valid_settings(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Test configuration validation with valid settings."""
    settings = Settings(
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info",
    )

    monkeypatch.setattr(
        cli_module,
        "load_settings",
        lambda: settings,
    )

    result = main(["--check-config"])

    captured = capsys.readouterr()

    assert result == 0
    assert "Configuration is valid." in captured.out
    assert "Port: 8000" in captured.out


def test_check_config_with_invalid_settings(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Test configuration validation failure."""

    def raise_configuration_error() -> None:
        raise ConfigurationError("Invalid AAPP-MART configuration.")

    monkeypatch.setattr(
        cli_module,
        "load_settings",
        raise_configuration_error,
    )

    result = main(["--check-config"])

    captured = capsys.readouterr()

    assert result == 1
    assert "Configuration error:" in captured.err
    assert "Invalid AAPP-MART configuration." in captured.err


def test_version_takes_precedence_over_config_check(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Test version argument takes precedence over configuration validation."""
    result = main(["--version", "--check-config"])

    captured = capsys.readouterr()

    assert result == 0
    assert captured.out.strip() == "0.0.3"
    assert "Configuration is valid." not in captured.out
