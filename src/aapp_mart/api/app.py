"""AAPP-MART API application entry point."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from aapp_mart.aapp.prediction import Prediction
from aapp_mart.agents import DiscoveryAgent, LateralMovementAgent, PrivilegeEscalationAgent, ReconAgent, ValidationAgent
from aapp_mart.api.routes.attack_graph import router as attack_graph_router
from aapp_mart.api.routes.prediction import router as prediction_router
from aapp_mart.api.routes.reports import router as reports_router
from aapp_mart.api.routes.risk import router as risk_router
from aapp_mart.api.routes.simulation import router as simulation_router
from aapp_mart.config import Settings, load_settings
from aapp_mart.engine.pipeline import ExecutionPipeline
from aapp_mart.mart.behavior import AgentBehavior
from aapp_mart.simulation.catalog import build_default_scenario_registry
from aapp_mart.simulation.simulator import Simulator
from aapp_mart.workflows.simulation import SimulationWorkflow


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create a FastAPI application with optional explicit settings."""

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncGenerator[None, None]:
        """Initialize and release application execution resources."""

        application_settings = settings or load_settings()
        application.state.settings = application_settings

        pipeline = ExecutionPipeline()

        pipeline.register_component(Prediction())

        agents: dict[str, AgentBehavior] = {
            "recon": ReconAgent(),
            "discovery": DiscoveryAgent(),
            "validation": ValidationAgent(),
            "privilege_escalation": PrivilegeEscalationAgent(),
            "lateral_movement": LateralMovementAgent(),
        }

        simulation_workflow = SimulationWorkflow(agents=agents)

        scenario_registry = build_default_scenario_registry()

        simulator = Simulator(
            registry=scenario_registry,
            step_executor=simulation_workflow,
        )

        pipeline.register_component(simulator)

        application.state.execution_pipeline = pipeline
        application.state.simulator = simulator

        try:
            yield
        finally:
            application.state.execution_pipeline = None
            application.state.simulator = None
            application.state.settings = None

    application = FastAPI(
        title="AAPP-MART Community Edition",
        description=("AI-powered autonomous attack path prediction and " "multi-agent red team simulation engine."),
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    application.include_router(prediction_router)
    application.include_router(simulation_router)
    application.include_router(risk_router)
    application.include_router(reports_router)
    application.include_router(attack_graph_router)

    @application.get("/health", tags=["Health"])
    async def health_check() -> dict[str, str]:
        """Return the application health status."""
        return {
            "status": "ok",
            "service": "aapp-mart",
        }

    return application


app = create_app()


__all__ = [
    "app",
    "create_app",
]
