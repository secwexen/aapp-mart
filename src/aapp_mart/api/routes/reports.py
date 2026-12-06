"""API routes for execution reports."""

from datetime import datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from aapp_mart.api.schemas import ContractMetadataSchema
from aapp_mart.engine.exceptions import ExecutionError
from aapp_mart.engine.pipeline import ExecutionPipeline

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)


class ReportResponse(BaseModel):
    """Response schema for an execution report."""

    model_config = ConfigDict(extra="forbid")

    execution_id: UUID
    component: str
    status: str
    output: dict[str, Any] = Field(default_factory=dict)
    error: dict[str, str] | None = None
    started_at: datetime | None = None
    completed_at: datetime
    metadata: ContractMetadataSchema | None = None
    summary: str


def _build_report_summary(result: Any) -> str:
    """Build a summary for the execution result."""
    status = result.status.value
    verification_status = result.output.get("verification_status")

    if verification_status == "not_verified":
        message = "Simulation output has not been independently verified."
        return f"Execution {status}. {message}"

    return f"Execution {status}."


@router.get(
    "/{execution_id}",
    response_model=ReportResponse,
)
async def get_execution_report(
    execution_id: UUID,
    http_request: Request,
) -> ReportResponse:
    """Retrieve the final report for an execution."""
    pipeline: ExecutionPipeline | None = getattr(
        http_request.app.state,
        "execution_pipeline",
        None,
    )

    if pipeline is None:
        raise HTTPException(
            status_code=503,
            detail={
                "error": "execution_pipeline_unavailable",
                "message": "Execution pipeline is unavailable.",
            },
        )

    try:
        result = pipeline.get_result(execution_id)

    except ExecutionError as exc:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "execution_not_found",
                "message": str(exc),
            },
        ) from exc

    if result is None:
        raise HTTPException(
            status_code=409,
            detail={
                "error": "execution_result_not_ready",
                "message": ("Execution has not produced a final result."),
            },
        )

    metadata = None
    if result.metadata is not None:
        metadata = ContractMetadataSchema.model_validate(result.metadata)

    error = dict(result.error) if result.error is not None else None

    return ReportResponse(
        execution_id=result.execution_id,
        component=result.component.value,
        status=result.status.value,
        output=dict(result.output),
        error=error,
        started_at=result.started_at,
        completed_at=result.completed_at,
        metadata=metadata,
        summary=_build_report_summary(result),
    )


__all__ = [
    "ReportResponse",
    "router",
]
