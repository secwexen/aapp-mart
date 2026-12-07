"""Integration tests for the API-to-ENGINE execution workflow."""

from typing import Any
from uuid import UUID

from fastapi.testclient import TestClient

from aapp_mart.aapp.models import PredictionMode
from aapp_mart.aapp.prediction import Prediction
from aapp_mart.aapp.predictor import PredictionBackend, Predictor
from aapp_mart.api.app import app
from aapp_mart.engine.contracts import ExecutionStatus, PredictionRequest, PredictionResult
from aapp_mart.events.event import Event
from aapp_mart.events.event_types import EventType


# pylint: disable=too-few-public-methods
class FakePredictionBackend:
    """Deterministic backend used to test the execution pipeline."""

    def predict(
        self,
        request: PredictionRequest,
        mode: PredictionMode,
    ) -> PredictionResult:
        """Return a predictable prediction result."""
        assert mode == PredictionMode.DETERMINISTIC

        return PredictionResult(
            subject=request.subject,
            predicted_paths=[
                {
                    "nodes": ["node-a", "node-b"],
                    "edges": ["edge-a"],
                }
            ],
            confidence=0.9,
            rationale="Integration test prediction result.",
            metadata=request.metadata,
        )


# pylint: disable=too-few-public-methods
class FailingPredictionBackend:
    """Backend that simulates a prediction execution failure."""

    def predict(
        self,
        request: PredictionRequest,
        mode: PredictionMode,
    ) -> PredictionResult:
        """Raise an exception to exercise the failure contract."""
        assert request.subject == "staging.example.test"
        assert mode == PredictionMode.DETERMINISTIC

        raise RuntimeError("Simulated prediction backend failure.")


def _prediction_payload() -> dict[str, object]:
    """Return a valid prediction API request."""
    return {
        "subject": "staging.example.test",
        "features": {
            "zeta": "value-z",
            "alpha": "value-a",
        },
        "objective": "assess_attack_paths",
        "model_name": "integration-test",
        "deterministic": True,
        "seed": 42,
    }


def _simulation_payload() -> dict[str, Any]:
    """Return a valid offline MART simulation API request."""
    return {
        "scenario": "offline_reconnaissance",
        "target": "staging.example.test",
        "parameters": {
            "observations": [
                {
                    "type": "host",
                    "value": "staging.example.test",
                },
                {
                    "type": "service",
                    "value": "https",
                },
            ],
        },
        "deterministic": True,
        "seed": 42,
    }


def _register_test_prediction(backend: PredictionBackend) -> None:
    """Replace the default AAPP component with a test-configured component."""
    pipeline = app.state.execution_pipeline

    assert pipeline is not None

    prediction = Prediction(
        predictor=Predictor(backend=backend),
    )

    pipeline.register_component(
        prediction,
        replace_existing=True,
    )


def test_api_prediction_executes_through_engine_lifecycle() -> None:
    """Verify successful API execution through the real ENGINE pipeline."""
    backend = FakePredictionBackend()

    with TestClient(app) as client:
        pipeline = app.state.execution_pipeline

        assert pipeline is not None

        events: list[Event] = []
        pipeline.event_publisher.subscribe(events.append)

        _register_test_prediction(backend)

        response = client.post(
            "/predictions/",
            json=_prediction_payload(),
        )

        assert response.status_code == 200

        result = response.json()
        execution_id = result["execution_id"]

        assert result["component"] == "aapp"
        assert result["status"] == "succeeded"
        assert result["error"] is None

        assert result["output"]["subject"] == "staging.example.test"
        assert result["output"]["confidence"] == 0.9
        assert result["output"]["rationale"] == ("Integration test prediction result.")

        assert result["output"]["predicted_paths"] == [
            {
                "nodes": ["node-a", "node-b"],
                "edges": ["edge-a"],
            }
        ]

        assert pipeline.get_state(UUID(execution_id)) == ExecutionStatus.SUCCEEDED

        assert [event.event_type for event in events] == [
            EventType.EXECUTION_SUBMITTED,
            EventType.EXECUTION_STARTED,
            EventType.EXECUTION_SUCCEEDED,
        ]

        assert all(event.payload["execution_id"] == execution_id for event in events)


def test_api_prediction_failure_preserves_engine_lifecycle() -> None:
    """Verify backend failures follow the ENGINE failure lifecycle."""
    backend = FailingPredictionBackend()

    with TestClient(app) as client:
        pipeline = app.state.execution_pipeline

        assert pipeline is not None

        events: list[Event] = []
        pipeline.event_publisher.subscribe(events.append)

        _register_test_prediction(backend)

        response = client.post(
            "/predictions/",
            json=_prediction_payload(),
        )

        assert response.status_code == 200

        result = response.json()
        execution_id = result["execution_id"]

        assert result["component"] == "aapp"
        assert result["status"] == "failed"

        assert result["error"]["type"] == "RuntimeError"
        assert result["error"]["message"] == ("Simulated prediction backend failure.")

        assert pipeline.get_state(UUID(execution_id)) == ExecutionStatus.FAILED

        assert [event.event_type for event in events] == [
            EventType.EXECUTION_SUBMITTED,
            EventType.EXECUTION_STARTED,
            EventType.EXECUTION_FAILED,
        ]

        assert all(event.payload["execution_id"] == execution_id for event in events)


def test_api_simulation_executes_through_engine_lifecycle() -> None:
    """Verify successful MART execution through the real ENGINE pipeline."""
    with TestClient(app) as client:
        pipeline = app.state.execution_pipeline

        assert pipeline is not None

        events: list[Event] = []
        pipeline.event_publisher.subscribe(events.append)

        response = client.post(
            "/simulations/",
            json=_simulation_payload(),
        )

        assert response.status_code == 200

        result = response.json()
        execution_id = result["execution_id"]

        assert result["component"] == "mart"
        assert result["status"] == "succeeded"
        assert result["error"] is None

        output = result["output"]

        assert output["result_kind"] == "simulation_result"
        assert output["verification_status"] == "not_verified"
        assert output["verification_scope"] == "offline_simulation_only"

        assert output["scenario"] == "offline_reconnaissance"

        assert output["summary"]["state"] == "completed"
        assert output["summary"]["total_steps"] == 1
        assert output["summary"]["completed_steps"] == 1

        simulation_events = output["events"]

        assert len(simulation_events) == 1

        simulation_event = simulation_events[0]

        assert simulation_event["step_id"] == "reconnaissance-001"
        assert simulation_event["action"] == "recon"
        assert simulation_event["agent_id"] == "recon"
        assert simulation_event["state"] == "completed"
        assert simulation_event["result_kind"] == "simulation_event"
        assert simulation_event["verification_status"] == "not_verified"

        agent_output = simulation_event["output"]

        assert agent_output["target"] == "staging.example.test"
        assert agent_output["observation_count"] == 2
        assert agent_output["execution_mode"] == "supplied_data_only"
        assert agent_output["network_activity"] is False

        assert pipeline.get_state(UUID(execution_id)) == ExecutionStatus.SUCCEEDED

        assert [event.event_type for event in events] == [
            EventType.EXECUTION_SUBMITTED,
            EventType.EXECUTION_STARTED,
            EventType.EXECUTION_SUCCEEDED,
        ]

        assert all(event.payload["execution_id"] == execution_id for event in events)


def test_api_simulation_failure_preserves_engine_lifecycle() -> None:
    """Verify MART agent failures follow the ENGINE failure lifecycle."""
    payload = _simulation_payload()
    payload["parameters"] = {
        "observations": [
            {},
        ],
    }

    with TestClient(app) as client:
        pipeline = app.state.execution_pipeline

        assert pipeline is not None

        events: list[Event] = []
        pipeline.event_publisher.subscribe(events.append)

        response = client.post(
            "/simulations/",
            json=payload,
        )

        assert response.status_code == 200

        result = response.json()
        execution_id = result["execution_id"]

        assert result["component"] == "mart"
        assert result["status"] == "failed"

        assert result["error"]["type"] == "ValueError"
        assert result["error"]["message"] == "Observation at index 0 must not be empty."

        assert pipeline.get_state(UUID(execution_id)) == ExecutionStatus.FAILED

        assert [event.event_type for event in events] == [
            EventType.EXECUTION_SUBMITTED,
            EventType.EXECUTION_STARTED,
            EventType.EXECUTION_FAILED,
        ]

        assert all(event.payload["execution_id"] == execution_id for event in events)


def test_api_simulation_rejects_invalid_request() -> None:
    """Verify invalid MART requests are rejected by API validation."""
    payload: dict[str, Any] = {
        "scenario": "offline_reconnaissance",
        "parameters": {
            "observations": [],
        },
        "deterministic": True,
        "seed": 42,
    }

    with TestClient(app) as client:
        response = client.post(
            "/simulations/",
            json=payload,
        )

        assert response.status_code == 422

        result = response.json()

        assert "detail" in result
        assert isinstance(result["detail"], list)


__all__ = [
    "test_api_prediction_executes_through_engine_lifecycle",
    "test_api_prediction_failure_preserves_engine_lifecycle",
    "test_api_simulation_executes_through_engine_lifecycle",
    "test_api_simulation_failure_preserves_engine_lifecycle",
    "test_api_simulation_rejects_invalid_request",
]
