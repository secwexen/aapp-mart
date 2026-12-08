"""Application workflow for AAPP prediction execution."""

from aapp_mart.engine.contracts import ComponentName, ExecutionRequest, ExecutionResult
from aapp_mart.engine.exceptions import ExecutionError
from aapp_mart.engine.pipeline import ExecutionPipeline


class PredictionWorkflow:  # pylint: disable=too-few-public-methods
    """Coordinate AAPP prediction through the ENGINE execution pipeline."""

    def __init__(self, pipeline: ExecutionPipeline) -> None:
        """Initialize the prediction workflow."""
        self._pipeline = pipeline

    def execute(self, request: ExecutionRequest) -> ExecutionResult:
        """Execute an AAPP prediction through ENGINE."""
        if request.component is not ComponentName.AAPP:
            raise ValueError("Prediction workflow only accepts AAPP execution requests.")

        if request.operation != "predict":
            raise ValueError("Prediction workflow only accepts the predict operation.")

        result = self._pipeline.submit(request)

        if result.component is not ComponentName.AAPP:
            raise ExecutionError(
                "Prediction execution returned an unexpected component.",
                execution_id=str(request.execution_id),
            )

        return result


__all__ = ["PredictionWorkflow"]
