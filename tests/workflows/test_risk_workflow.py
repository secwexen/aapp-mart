"""Tests for the risk assessment workflow."""

from collections.abc import Mapping
from typing import Any

import pytest

from aapp_mart.engine.contracts import ComponentName, ExecutionRequest, ExecutionStatus, new_contract_metadata
from aapp_mart.workflows.risk import RiskWorkflow


class FakeRiskEvaluator:  # pylint: disable=too-few-public-methods
    """Provide a deterministic risk evaluator for tests."""

    def __init__(
        self,
        output: Mapping[str, Any] | None = None,
        error: Exception | None = None,
    ) -> None:
        self.output = output or {
            "risk_level": "high",
            "risk_score": 85,
        }
        self.error = error
        self.received_payload: Mapping[str, Any] | None = None
        self.received_deterministic: bool | None = None
        self.received_seed: int | None = None

    def evaluate(
        self,
        payload: Mapping[str, Any],
        *,
        deterministic: bool,
        seed: int | None,
    ) -> Mapping[str, Any]:
        """Return a configured result or raise a configured error."""
        self.received_payload = payload
        self.received_deterministic = deterministic
        self.received_seed = seed

        if self.error is not None:
            raise self.error

        return self.output


def create_request(
    component: ComponentName = ComponentName.RISK,
    operation: str = "assess",
) -> ExecutionRequest:
    """Create a standard risk execution request."""
    return ExecutionRequest(
        component=component,
        operation=operation,
        payload={"asset": "test-server"},
        metadata=new_contract_metadata(correlation_id="unit-test"),
        deterministic=True,
        seed=42,
    )


def test_component_name() -> None:
    """The workflow must expose the RISK component name."""
    workflow = RiskWorkflow(FakeRiskEvaluator())

    assert workflow.component_name is ComponentName.RISK


def test_successful_risk_assessment() -> None:
    """The workflow must return a successful execution result."""
    evaluator = FakeRiskEvaluator()
    workflow = RiskWorkflow(evaluator)

    result = workflow.execute(create_request())

    assert result.component is ComponentName.RISK
    assert result.status is ExecutionStatus.SUCCEEDED
    assert result.output == {
        "risk_level": "high",
        "risk_score": 85,
    }
    assert result.error is None


def test_evaluator_receives_execution_parameters() -> None:
    """The workflow must forward payload and execution parameters."""
    evaluator = FakeRiskEvaluator()
    workflow = RiskWorkflow(evaluator)

    request = create_request()
    workflow.execute(request)

    assert evaluator.received_payload == request.payload
    assert evaluator.received_deterministic is True
    assert evaluator.received_seed == 42


def test_execution_metadata_is_preserved() -> None:
    """The workflow must preserve request metadata."""
    workflow = RiskWorkflow(FakeRiskEvaluator())

    request = create_request()
    result = workflow.execute(request)

    assert result.metadata == request.metadata


def test_execution_id_is_preserved() -> None:
    """The workflow must preserve the execution identifier."""
    workflow = RiskWorkflow(FakeRiskEvaluator())

    request = create_request()
    result = workflow.execute(request)

    assert result.execution_id == request.execution_id


def test_wrong_component_returns_failed_result() -> None:
    """A request for another component must fail."""
    workflow = RiskWorkflow(FakeRiskEvaluator())

    result = workflow.execute(create_request(component=ComponentName.AAPP))

    assert result.status is ExecutionStatus.FAILED
    assert result.error is not None
    assert result.error["type"] == "ValueError"


def test_unsupported_operation_returns_failed_result() -> None:
    """Unsupported risk operations must fail."""
    workflow = RiskWorkflow(FakeRiskEvaluator())

    result = workflow.execute(create_request(operation="predict"))

    assert result.status is ExecutionStatus.FAILED
    assert result.error is not None
    assert result.error["type"] == "ValueError"
    assert "Unsupported risk operation" in result.error["message"]


def test_evaluator_exception_returns_failed_result() -> None:
    """Evaluator exceptions must be normalized into execution results."""
    evaluator = FakeRiskEvaluator(error=RuntimeError("Risk evaluation failed."))
    workflow = RiskWorkflow(evaluator)

    result = workflow.execute(create_request())

    assert result.status is ExecutionStatus.FAILED
    assert result.error is not None
    assert result.error["type"] == "RuntimeError"
    assert result.error["message"] == "Risk evaluation failed."


def test_failed_result_preserves_execution_id() -> None:
    """Failed executions must preserve the original execution ID."""
    evaluator = FakeRiskEvaluator(error=RuntimeError("Evaluation error."))
    workflow = RiskWorkflow(evaluator)

    request = create_request()
    result = workflow.execute(request)

    assert result.execution_id == request.execution_id


def test_evaluator_without_evaluate_method_is_rejected() -> None:
    """An invalid evaluator must be rejected during initialization."""

    class InvalidEvaluator:  # pylint: disable=too-few-public-methods
        """Evaluator without the required method."""

    with pytest.raises(TypeError, match="must implement evaluate"):
        RiskWorkflow(InvalidEvaluator())  # type: ignore[arg-type]
