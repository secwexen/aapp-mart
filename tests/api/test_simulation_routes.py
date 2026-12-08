"""Tests for the MART simulation API route."""

from fastapi.testclient import TestClient

from aapp_mart.api.app import app


def test_simulation_route_is_registered() -> None:
    """Verify that the simulation route is registered."""
    response = TestClient(app).get("/openapi.json")

    assert response.status_code == 200
    assert "/simulations/" in response.json()["paths"]
    assert "post" in response.json()["paths"]["/simulations/"]


def test_simulation_executes_through_engine_pipeline() -> None:
    """Verify that a valid simulation request uses ENGINE execution."""
    payload: dict[str, object] = {
        "scenario": "offline_reconnaissance",
        "target": "staging.example.test",
        "parameters": {
            "observations": [
                {
                    "asset": "host-01",
                    "source": "provided",
                },
            ],
        },
        "seed": 42,
        "deterministic": True,
    }

    with TestClient(app) as client:
        response = client.post("/simulations/", json=payload)

    assert response.status_code == 200

    result = response.json()

    print("\nSIMULATION RESPONSE:")
    print(result)

    assert result["component"] == "mart"
    assert result["status"] == "succeeded"


def test_simulation_rejects_invalid_request() -> None:
    """Verify that invalid simulation requests are rejected."""
    response = TestClient(app).post("/simulations/", json={})

    assert response.status_code == 422


def test_simulation_returns_failed_execution_for_unknown_scenario() -> None:
    """Verify that an unknown scenario produces a failed execution result."""
    payload: dict[str, object] = {
        "scenario": "unknown_scenario",
        "target": "staging.example.test",
        "parameters": {},
        "seed": 42,
        "deterministic": True,
    }

    with TestClient(app) as client:
        response = client.post("/simulations/", json=payload)

    assert response.status_code == 200

    result = response.json()

    assert result["component"] == "mart"
    assert result["status"] == "failed"
    assert result["error"] is not None
