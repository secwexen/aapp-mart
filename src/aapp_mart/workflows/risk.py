"""ENGINE-compatible workflow for risk assessment."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any, Protocol

from aapp_mart.engine.contracts import ComponentName, ExecutionRequest, ExecutionResult, ExecutionStatus


class RiskEvaluator(Protocol):  # pylint: disable=too-few-public-methods
    """Contract for pluggable risk assessment implementations."""

    def evaluate(
        self,
        payload: Mapping[str, Any],
        *,
        deterministic: bool,
        seed: int | None,
    ) -> Mapping[str, Any]:
        """Evaluate the supplied risk assessment input."""
        ...


class RiskWorkflow:  # pylint: disable=too-few-public-methods
    """Execute risk assessments through the shared ENGINE contract."""

    def __init__(self, evaluator: RiskEvaluator) -> None:
        """Initialize the workflow with a risk evaluator."""
        if not callable(getattr(evaluator, "evaluate", None)):
            raise TypeError("Risk evaluator must implement evaluate().")

        self._evaluator = evaluator

    @property
    def component_name(self) -> ComponentName:
        """Return the component identifier used by ENGINE."""
        return ComponentName.RISK

    def execute(self, request: ExecutionRequest) -> ExecutionResult:
        """Execute a risk assessment and return a normalized result."""
        started_at = datetime.now(timezone.utc)

        try:
            if request.component is not ComponentName.RISK:
                raise ValueError("Execution request component must be RISK.")

            if request.operation != "assess":
                raise ValueError(f"Unsupported risk operation: {request.operation}")

            output = self._evaluator.evaluate(
                request.payload,
                deterministic=request.deterministic,
                seed=request.seed,
            )

            return ExecutionResult(
                execution_id=request.execution_id,
                component=ComponentName.RISK,
                status=ExecutionStatus.SUCCEEDED,
                output=dict(output),
                started_at=started_at,
                completed_at=datetime.now(timezone.utc),
                metadata=request.metadata,
            )

        except Exception as exc:  # pylint: disable=broad-exception-caught
            return ExecutionResult(
                execution_id=request.execution_id,
                component=ComponentName.RISK,
                status=ExecutionStatus.FAILED,
                error={
                    "type": type(exc).__name__,
                    "message": str(exc),
                },
                started_at=started_at,
                completed_at=datetime.now(timezone.utc),
                metadata=request.metadata,
            )


__all__ = [
    "RiskEvaluator",
    "RiskWorkflow",
]
