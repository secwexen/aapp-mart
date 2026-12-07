"""Tests for the AAPP-MART API application."""

from importlib import import_module

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from aapp_mart.config import Settings

app_module = import_module("aapp_mart.api.app")


def create_test_settings() -> Settings:
    """Create settings for application tests."""
    return Settings(
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info",
    )


def test_create_app_returns_fastapi_instance() -> None:
    """Test application factory returns a FastAPI instance."""
    application = app_module.create_app()

    assert isinstance(application, FastAPI)


def test_application_metadata() -> None:
    """Test application metadata and documentation routes."""
    application = app_module.create_app()

    assert application.title == "AAPP-MART Community Edition"
    assert application.docs_url == "/docs"
    assert application.redoc_url == "/redoc"


def test_health_endpoint() -> None:
    """Test application health endpoint."""
    application = app_module.create_app()

    with TestClient(application) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "aapp-mart",
    }


def test_lifespan_initializes_application_state() -> None:
    """Test lifespan initializes execution resources."""
    settings = create_test_settings()
    application = app_module.create_app(settings=settings)

    with TestClient(application):
        assert application.state.settings is settings
        assert application.state.execution_pipeline is not None
        assert application.state.simulator is not None


def test_lifespan_cleans_up_application_state() -> None:
    """Test lifespan releases execution resources on shutdown."""
    settings = create_test_settings()
    application = app_module.create_app(settings=settings)

    with TestClient(application):
        assert application.state.execution_pipeline is not None
        assert application.state.simulator is not None

    assert application.state.execution_pipeline is None
    assert application.state.simulator is None
    assert application.state.settings is None


def test_default_settings_are_loaded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Test application loads default settings when none are provided."""
    settings = create_test_settings()

    monkeypatch.setattr(
        app_module,
        "load_settings",
        lambda: settings,
    )

    application = app_module.create_app()

    with TestClient(application):
        assert application.state.settings is settings
