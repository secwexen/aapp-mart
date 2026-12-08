"""API routes for MART simulation."""

from fastapi import APIRouter, HTTPException, Request

from aapp_mart.api.schemas import ExecutionResponseSchema, SimulationRequestSchema
from aapp_mart.engine.contracts import ComponentName, ExecutionRequest, new_contract_metadata
from aapp_mart.engine.exceptions import ComponentNotRegisteredError, ContractValidationError, ExecutionError
from aapp_mart.engine.pipeline import ExecutionPipeline

router = APIRouter(
    prefix="/simulations",
    tags=["Simulations"],
)


@router.post(
    "/",
    response_model=ExecutionResponseSchema,
    status_code=200,
)
async def create_simulation(
    request: SimulationRequestSchema,
    http_request: Request,
) -> ExecutionResponseSchema:
    """Execute a MART simulation through the ENGINE pipeline."""
    pipeline: ExecutionPipeline | None = getattr(
        http_request.app.state,
        "execution_pipeline",
        None,
    )

    if pipeline is None:
        raise HTTPException(
            status_code=503,
            detail="Execution pipeline is not available.",
        )

    try:
        execution_request = ExecutionRequest(
            component=ComponentName.MART,
            operation="simulate",
            payload=request.model_dump(),
            metadata=new_contract_metadata(),
            deterministic=request.deterministic,
            seed=request.seed,
        )

        result = pipeline.submit(execution_request)

        return ExecutionResponseSchema.model_validate(result)

    except ContractValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except ComponentNotRegisteredError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    except ExecutionError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


__all__ = ["router"]
