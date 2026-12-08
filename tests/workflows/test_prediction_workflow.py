"""Tests for the AAPP prediction workflow."""

from types import SimpleNamespace
from typing import Any

import pytest

from aapp_mart.engine.contracts import ComponentName, ExecutionRequest, new_contract_metadata
from aapp_mart.engine.exceptions import ExecutionError
from aapp_mart.workflows.prediction import PredictionWorkflow


class FakeExecutionPipeline:  # pylint: disable=too-few-public-methods
    """Provide a lightweight ENGINE pipeline substitute."""

    def __init__(self, result: Any = None) -> None:
        self.result = result
        self.received_request: ExecutionRequest | None = None

    def submit(self, request: ExecutionRequest) -> Any:
        """Capture the request and return the configured result."""
        self.received_request = request
        return self.result


def create_request(
    component: ComponentName = ComponentName.AAPP,
    operation: str = "predict",
) -> ExecutionRequest:
    """Create a standard AAPP prediction request."""
    return ExecutionRequest(
        component=component,
        operation=operation,
        payload={"subject_id": "test-subject"},
        metadata=new_contract_metadata(correlation_id="unit-test"),
        deterministic=True,
        seed=42,
    )


def test_successful_prediction_execution() -> None:
    """The workflow must return the pipeline result."""
    expected_result = SimpleNamespace(
        component=ComponentName.AAPP,
        output={"prediction": "high"},
    )
    pipeline = FakeExecutionPipeline(expected_result)
    workflow = PredictionWorkflow(pipeline)  # type: ignore[arg-type]

    result: Any = workflow.execute(create_request())

    assert result is expected_result


def test_prediction_request_is_forwarded_to_pipeline() -> None:
    """The original request must be submitted to ENGINE."""
    pipeline = FakeExecutionPipeline(SimpleNamespace(component=ComponentName.AAPP))
    workflow = PredictionWorkflow(pipeline)  # type: ignore[arg-type]

    request = create_request()
    workflow.execute(request)

    assert pipeline.received_request is request


def test_wrong_component_is_rejected() -> None:
    """Requests for components other than AAPP must be rejected."""
    pipeline = FakeExecutionPipeline()
    workflow = PredictionWorkflow(pipeline)  # type: ignore[arg-type]

    with pytest.raises(ValueError):
        workflow.execute(create_request(component=ComponentName.MART))
        workflow.execute(create_request(component=ComponentName.MART))

    assert pipeline.received_request is None


def test_unsupported_operation_is_rejected() -> None:
    """Operations other than predict must be rejected."""
    pipeline = FakeExecutionPipeline()
    workflow = PredictionWorkflow(pipeline)  # type: ignore[arg-type]

    with pytest.raises(ValueError):
        workflow.execute(create_request(operation="assess"))
        workflow.execute(create_request(operation="assess"))

    assert pipeline.received_request is None


def test_unexpected_pipeline_component_raises_execution_error() -> None:
    """An unexpected component result must raise ExecutionError."""
    pipeline = FakeExecutionPipeline(SimpleNamespace(component=ComponentName.MART))
    workflow = PredictionWorkflow(pipeline)  # type: ignore[arg-type]

    with pytest.raises(ExecutionError):
        workflow.execute(create_request())


def test_pipeline_result_is_not_modified() -> None:
    """The workflow must preserve the pipeline execution result."""
    expected_result = SimpleNamespace(
        component=ComponentName.AAPP,
        output={"prediction": "medium"},
        metadata={"engine": "test"},
    )
    pipeline = FakeExecutionPipeline(expected_result)
    workflow = PredictionWorkflow(pipeline)  # type: ignore[arg-type]

    result: Any = workflow.execute(create_request())

    assert result is expected_result
    assert result.output == {"prediction": "medium"}
    assert result.metadata is not None
