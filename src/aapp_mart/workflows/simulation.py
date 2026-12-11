"""MART simulation workflow implementation."""

from collections.abc import Mapping
from typing import Any

from aapp_mart.engine.contracts import SimulationRequest
from aapp_mart.mart.behavior import AgentBehavior, AgentContext
from aapp_mart.mart.coordinator import MARTCoordinator
from aapp_mart.mart.strategy import SequentialStrategy, StrategyStep
from aapp_mart.simulation.scenario import SimulationScenario
from aapp_mart.simulation.step import SimulationStep
from aapp_mart.workflows.base import BaseWorkflow


class SimulationWorkflow(BaseWorkflow):
    """Execute simulation steps through MART agent coordination."""

    def __init__(
        self,
        agents: Mapping[str, AgentBehavior],
    ) -> None:
        """Initialize the workflow with registered agents."""
        if not agents:
            raise ValueError("At least one agent must be registered.")

        for agent_id, agent in agents.items():
            if not agent_id.strip():
                raise ValueError("Agent ID cannot be empty.")

            if agent.agent_id != agent_id:
                raise ValueError("Registered agent ID does not match its key.")

        self._agents = dict(agents)

    def validate_scenario(
        self,
        scenario: SimulationScenario,
        steps: tuple[SimulationStep, ...],
    ) -> None:
        """Validate all scenario actions before executing any step."""
        del scenario

        for step in steps:
            agent_id = step.action.strip()

            if not agent_id:
                raise ValueError(f"Simulation step '{step.step_id}' has no action.")

            if agent_id not in self._agents:
                raise ValueError(f"Agent '{agent_id}' is not registered.")

    def execute_step(
        self,
        scenario: SimulationScenario,
        step: SimulationStep,
        request: SimulationRequest,
        step_seed: int,
    ) -> Mapping[str, Any]:
        """Execute one simulation step through MARTCoordinator."""
        agent_id = step.action.strip()

        if not agent_id:
            raise ValueError(f"Simulation step '{step.step_id}' has no action.")

        agent = self._agents.get(agent_id)

        if agent is None:
            raise ValueError(f"Agent '{agent_id}' is not registered.")

        parameters: dict[str, Any] = dict(scenario.parameters)
        parameters.update(request.parameters)
        parameters.update(step.parameters)
        parameters["step_seed"] = step_seed
        parameters["deterministic"] = request.deterministic

        context = AgentContext(
            agent_id=agent_id,
            scenario_id=scenario.scenario_id,
            target=request.target,
            parameters=parameters,
        )

        strategy_step = StrategyStep(
            agent_id=agent_id,
            context=context,
            order=0,
        )

        strategy = SequentialStrategy(
            steps=(strategy_step,),
        )

        coordinator = MARTCoordinator(
            agents={agent_id: agent},
            strategy=strategy,
        )

        result = coordinator.execute()

        if not result.succeeded:
            raise RuntimeError(f"Agent '{agent_id}' did not complete successfully.")

        if len(result.results) != 1:
            raise RuntimeError("Simulation step must produce exactly one agent result.")

        agent_result = result.results[0]

        return {
            "step_id": step.step_id,
            "step_name": step.name,
            "action": agent_id,
            "agent_id": agent_result.agent_id,
            "state": agent_result.state.value,
            "result_kind": "simulation_event",
            "verification_status": "not_verified",
            "output": dict(agent_result.output),
            "metadata": dict(agent_result.metadata),
        }
