"""Tests for the execution reports API route."""

# pylint: disable=redefined-outer-name

from collections.abc import Generator, Mapping
from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from aapp_mart.api.app import app
from aapp_mart.engine.contracts import (
    ComponentName,
    ExecutionRequest,
    ExecutionResult,
    ExecutionStatus,
    new_contract_metadata,
)
from aapp_mart.engine.pipeline import ExecutionPipeline


# pylint: disable=too-few-public-methods
class MockReportComponent:
    """Component used to test execution report retrieval."""

    component_name = ComponentName.AAPP

    def __init__(
        self,
        *,
        should_fail: bool = False,
        output: Mapping[str, Any] | None = None,
    ) -> None:
        """Initialize the mock component."""
        self.should_fail = should_fail
        self.output = dict(output or {})

    def execute(self, request: ExecutionRequest) -> ExecutionResult:
        """Return a controlled execution result."""
        now = datetime.now(UTC)

        error = None
        status = ExecutionStatus.SUCCEEDED

        if self.should_fail:
            status = ExecutionStatus.FAILED
            error = {
                "type": "RuntimeError",
                "message": "Test execution failed.",
            }

        return ExecutionResult(
            execution_id=request.execution_id,
            component=request.component,
            status=status,
            output=self.output,
            error=error,
            started_at=now,
            completed_at=now,
            metadata=request.metadata,
        )


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Create a test client with application lifespan enabled."""
    with TestClient(app) as test_client:
        yield test_client


def get_test_pipeline() -> ExecutionPipeline:
    """Return the pipeline initialized by the application lifespan."""
    pipeline = cast(
        ExecutionPipeline,
        getattr(app.state, "execution_pipeline"),
    )
    return pipeline


def execute_test_request(
    *,
    should_fail: bool = False,
    output: Mapping[str, Any] | None = None,
) -> UUID:
    """Execute a test request through the ENGINE pipeline."""
    pipeline = get_test_pipeline()

    pipeline.register_component(
        MockReportComponent(
            should_fail=should_fail,
            output=output,
        ),
        replace_existing=True,
    )

    request = ExecutionRequest(
        component=ComponentName.AAPP,
        operation="test",
        payload={},
        metadata=new_contract_metadata(),
    )

    pipeline.submit(request)

    return request.execution_id


def test_report_route_is_registered(
    client: TestClient,
) -> None:
    """Verify that the report endpoint is registered."""
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/reports/{execution_id}" in response.json()["paths"]
    assert "get" in response.json()["paths"]["/reports/{execution_id}"]


def test_successful_execution_report(
    client: TestClient,
) -> None:
    """Verify that successful execution reports are returned."""
    execution_id = execute_test_request(
        output={"result": "success"},
    )

    response = client.get(f"/reports/{execution_id}")

    assert response.status_code == 200

    report = response.json()

    assert report["execution_id"] == str(execution_id)
    assert report["component"] == "aapp"
    assert report["status"] == "succeeded"
    assert report["output"] == {"result": "success"}
    assert report["error"] is None
    assert report["metadata"] is not None
    assert report["started_at"] is not None
    assert report["completed_at"] is not None
    assert report["summary"] == "Execution succeeded."


def test_failed_execution_report(
    client: TestClient,
) -> None:
    """Verify that failed execution reports preserve error details."""
    execution_id = execute_test_request(should_fail=True)

    response = client.get(f"/reports/{execution_id}")

    assert response.status_code == 200

    report = response.json()

    assert report["status"] == "failed"
    assert report["error"] == {
        "type": "RuntimeError",
        "message": "Test execution failed.",
    }


def test_simulation_report_is_not_verified(
    client: TestClient,
) -> None:
    """Verify that simulated results are not marked as verified."""
    execution_id = execute_test_request(
        output={
            "result_kind": "simulation_result",
            "verification_status": "not_verified",
            "verification_scope": "offline_simulation_only",
        },
    )

    response = client.get(f"/reports/{execution_id}")

    assert response.status_code == 200

    report = response.json()

    assert report["output"]["verification_status"] == "not_verified"
    assert "not been independently verified" in report["summary"]


def test_report_returns_not_found_for_unknown_execution(
    client: TestClient,
) -> None:
    """Verify that unknown execution IDs return HTTP 404."""
    response = client.get(f"/reports/{uuid4()}")

    assert response.status_code == 404
    assert response.json()["detail"]["error"] == "execution_not_found"


def test_report_returns_conflict_when_result_is_not_ready(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that unfinished executions return HTTP 409."""
    pipeline = get_test_pipeline()

    # pylint: disable=useless-return
    def get_pending_result(
        execution_id: UUID,
    ) -> ExecutionResult | None:
        """Simulate an execution without a final result."""
        del execution_id
        return None

    monkeypatch.setattr(
        pipeline,
        "get_result",
        get_pending_result,
    )

    response = client.get(f"/reports/{uuid4()}")

    assert response.status_code == 409
    assert response.json()["detail"]["error"] == "execution_result_not_ready"


def test_report_rejects_invalid_execution_id(
    client: TestClient,
) -> None:
    """Verify that invalid execution IDs return HTTP 422."""
    response = client.get("/reports/invalid-uuid")

    assert response.status_code == 422


def test_report_retrieval_does_not_change_execution_state(
    client: TestClient,
) -> None:
    """Verify that report retrieval does not modify execution state."""
    execution_id = execute_test_request(
        output={"result": "lifecycle_test"},
    )

    pipeline = get_test_pipeline()
    original_result = pipeline.get_result(execution_id)

    assert original_result is not None

    first_response = client.get(f"/reports/{execution_id}")
    second_response = client.get(f"/reports/{execution_id}")

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    current_result = pipeline.get_result(execution_id)

    assert current_result == original_result
    assert first_response.json() == second_response.json()
