"""Tests for the MART simulation workflow."""

from typing import Any

import pytest

from aapp_mart.engine.contracts import SimulationRequest, new_contract_metadata
from aapp_mart.mart.behavior import AgentBehaviorResult, AgentContext
from aapp_mart.mart.state import AgentState
from aapp_mart.simulation.registry import SimulationScenarioRegistry
from aapp_mart.simulation.scenario import SimulationScenario
from aapp_mart.simulation.simulator import Simulator
from aapp_mart.simulation.state import SimulationState
from aapp_mart.simulation.step import SimulationStep
from aapp_mart.workflows.simulation import SimulationWorkflow


class RecordingAgent:
    """Provide a controllable agent for workflow tests."""

    def __init__(
        self,
        agent_id: str,
        *,
        state: AgentState = AgentState.IDLE,
        fail: bool = False,
        result_state: AgentState = AgentState.COMPLETED,
    ) -> None:
        """Initialize the recording agent."""
        self._agent_id = agent_id
        self._state = state
        self._fail = fail
        self._result_state = result_state
        self.contexts: list[AgentContext] = []

    @property
    def agent_id(self) -> str:
        """Return the agent identifier."""
        return self._agent_id

    @property
    def state(self) -> AgentState:
        """Return the agent state."""
        return self._state

    def execute(self, context: AgentContext) -> AgentBehaviorResult:
        """Record and execute an agent task."""
        self.contexts.append(context)

        if self._fail:
            self._state = AgentState.FAILED
            raise RuntimeError("Agent execution failed.")

        self._state = self._result_state

        return AgentBehaviorResult(
            agent_id=self._agent_id,
            state=self._state,
            output={"observed": True},
            metadata={"source": "test"},
        )


def create_request(
    *,
    parameters: dict[str, Any] | None = None,
    seed: int = 42,
    deterministic: bool = True,
) -> SimulationRequest:
    """Create a valid simulation request."""
    return SimulationRequest(
        scenario="test-scenario",
        target="test-target",
        parameters=parameters or {},
        metadata=new_contract_metadata("workflow-test"),
        seed=seed,
        deterministic=deterministic,
    )


def create_scenario(
    *,
    parameters: dict[str, Any] | None = None,
) -> SimulationScenario:
    """Create a scenario with one simulation step."""
    return SimulationScenario(
        scenario_id="test-scenario",
        name="Test Scenario",
        parameters=parameters or {},
        steps=(
            SimulationStep(
                step_id="step-1",
                name="Test Step",
                action="recon",
                parameters={"step_value": "step"},
            ),
        ),
    )


class TestSimulationWorkflow:
    """Test SimulationWorkflow behavior."""

    def test_simulator_validates_all_steps_before_execution(self) -> None:
        """Reject invalid scenarios before executing any agent."""
        recon = RecordingAgent("recon")
        workflow = SimulationWorkflow(
            agents={"recon": recon},
        )

        scenario = SimulationScenario(
            scenario_id="test-scenario",
            name="Invalid Scenario",
            steps=(
                SimulationStep(
                    step_id="step-1",
                    name="Valid Step",
                    action="recon",
                ),
                SimulationStep(
                    step_id="step-2",
                    name="Invalid Step",
                    action="unknown_agent",
                ),
            ),
        )

        registry = SimulationScenarioRegistry()
        registry.register(scenario)

        simulator = Simulator(
            registry=registry,
            step_executor=workflow,
        )

        with pytest.raises(
            ValueError,
            match="Agent 'unknown_agent' is not registered",
        ):
            simulator.simulate(create_request())

        assert not recon.contexts

    def test_initialization_requires_agents(self) -> None:
        """Reject an empty agent registry."""
        with pytest.raises(
            ValueError,
            match="At least one agent must be registered",
        ):
            SimulationWorkflow(agents={})

    def test_initialization_rejects_empty_agent_id(self) -> None:
        """Reject an empty registered agent identifier."""
        agent = RecordingAgent("recon")

        with pytest.raises(
            ValueError,
            match="Agent ID cannot be empty",
        ):
            SimulationWorkflow(agents={"": agent})

    def test_initialization_rejects_mismatched_agent_id(self) -> None:
        """Reject a registry key that differs from the agent ID."""
        agent = RecordingAgent("recon")

        with pytest.raises(
            ValueError,
            match="Registered agent ID does not match its key",
        ):
            SimulationWorkflow(agents={"discovery": agent})

    def test_execute_step_returns_simulation_event(self) -> None:
        """Return an explicitly unverified simulation event."""
        agent = RecordingAgent("recon")
        workflow = SimulationWorkflow(agents={"recon": agent})
        scenario = create_scenario()

        event = workflow.execute_step(
            scenario,
            scenario.steps[0],
            create_request(),
            12345,
        )

        assert event["step_id"] == "step-1"
        assert event["step_name"] == "Test Step"
        assert event["action"] == "recon"
        assert event["agent_id"] == "recon"
        assert event["state"] == AgentState.COMPLETED.value
        assert event["result_kind"] == "simulation_event"
        assert event["verification_status"] == "not_verified"
        assert event["output"] == {"observed": True}
        assert event["metadata"] == {"source": "test"}

    def test_execute_step_selects_agent_using_action(self) -> None:
        """Select the registered agent identified by the step action."""
        recon = RecordingAgent("recon")
        discovery = RecordingAgent("discovery")
        workflow = SimulationWorkflow(
            agents={
                "recon": recon,
                "discovery": discovery,
            },
        )
        scenario = create_scenario()
        step = SimulationStep(
            step_id="step-2",
            name="Discovery Step",
            action="discovery",
        )

        workflow.execute_step(
            scenario,
            step,
            create_request(),
            100,
        )

        assert not recon.contexts
        assert len(discovery.contexts) == 1

    def test_execute_step_rejects_empty_action(self) -> None:
        """Reject a step without an agent action."""
        workflow = SimulationWorkflow(
            agents={"recon": RecordingAgent("recon")},
        )
        scenario = create_scenario()
        step = SimulationStep(
            step_id="step-empty",
            name="Empty Action",
        )

        with pytest.raises(ValueError, match="has no action"):
            workflow.execute_step(
                scenario,
                step,
                create_request(),
                100,
            )

    def test_validate_scenario_rejects_empty_action(self) -> None:
        """Reject scenarios containing a step without an action."""
        workflow = SimulationWorkflow(
            agents={"recon": RecordingAgent("recon")},
        )
        scenario = create_scenario()
        invalid_step = SimulationStep(
            step_id="step-empty",
            name="Empty Action",
        )

        with pytest.raises(
            ValueError,
            match="has no action",
        ):
            workflow.validate_scenario(
                scenario,
                (invalid_step,),
            )

    def test_execute_step_rejects_unregistered_agent(self) -> None:
        """Reject an action that does not identify a registered agent."""
        workflow = SimulationWorkflow(
            agents={"recon": RecordingAgent("recon")},
        )
        scenario = create_scenario()
        step = SimulationStep(
            step_id="step-unknown",
            name="Unknown Agent",
            action="unknown",
        )

        with pytest.raises(
            ValueError,
            match="Agent 'unknown' is not registered",
        ):
            workflow.execute_step(
                scenario,
                step,
                create_request(),
                100,
            )

    def test_execute_step_rejects_disabled_agent(self) -> None:
        """Reject a registered agent in the disabled state."""
        agent = RecordingAgent(
            "recon",
            state=AgentState.DISABLED,
        )
        workflow = SimulationWorkflow(agents={"recon": agent})
        scenario = create_scenario()

        with pytest.raises(ValueError, match="is disabled"):
            workflow.execute_step(
                scenario,
                scenario.steps[0],
                create_request(),
                100,
            )

        assert not agent.contexts

    def test_execute_step_merges_parameters_in_precedence_order(self) -> None:
        """Apply scenario, request, and step parameter precedence."""
        agent = RecordingAgent("recon")
        workflow = SimulationWorkflow(agents={"recon": agent})
        scenario = create_scenario(
            parameters={
                "shared": "scenario",
                "scenario_only": True,
            },
        )
        request = create_request(
            parameters={
                "shared": "request",
                "request_only": True,
            },
        )
        step = SimulationStep(
            step_id="step-parameters",
            name="Parameter Step",
            action="recon",
            parameters={
                "shared": "step",
                "step_only": True,
            },
        )

        workflow.execute_step(
            scenario,
            step,
            request,
            9876,
        )

        parameters = agent.contexts[0].parameters

        assert parameters["shared"] == "step"
        assert parameters["scenario_only"] is True
        assert parameters["request_only"] is True
        assert parameters["step_only"] is True
        assert parameters["step_seed"] == 9876
        assert parameters["deterministic"] is True

    def test_execute_step_passes_non_deterministic_flag(self) -> None:
        """Pass the non-deterministic execution flag to the agent."""
        agent = RecordingAgent("recon")
        workflow = SimulationWorkflow(agents={"recon": agent})
        scenario = create_scenario()

        workflow.execute_step(
            scenario,
            scenario.steps[0],
            create_request(deterministic=False),
            9876,
        )

        assert agent.contexts[0].parameters["deterministic"] is False

    def test_execute_step_propagates_agent_failure(self) -> None:
        """Propagate an exception raised by the agent."""
        agent = RecordingAgent("recon", fail=True)
        workflow = SimulationWorkflow(agents={"recon": agent})
        scenario = create_scenario()

        with pytest.raises(
            RuntimeError,
            match="Agent execution failed",
        ):
            workflow.execute_step(
                scenario,
                scenario.steps[0],
                create_request(),
                100,
            )

        assert agent.state is AgentState.FAILED

    def test_simulator_propagates_non_completed_agent_result(self) -> None:
        """Stop simulation when an agent returns a failed result."""
        agent = RecordingAgent(
            "recon",
            result_state=AgentState.FAILED,
        )
        workflow = SimulationWorkflow(agents={"recon": agent})

        scenario = SimulationScenario(
            scenario_id="test-scenario",
            name="Failed Agent Scenario",
            steps=(
                SimulationStep(
                    step_id="step-1",
                    name="Failed Step",
                    action="recon",
                ),
                SimulationStep(
                    step_id="step-2",
                    name="Must Not Execute",
                    action="recon",
                ),
            ),
        )

        registry = SimulationScenarioRegistry()
        registry.register(scenario)

        simulator = Simulator(
            registry=registry,
            step_executor=workflow,
        )

        with pytest.raises(
            RuntimeError,
            match="did not complete successfully",
        ):
            simulator.simulate(create_request())

        assert agent.state is AgentState.FAILED
        assert len(agent.contexts) == 1
        assert simulator.state is SimulationState.FAILED

    def test_execute_step_uses_scenario_and_target_context(self) -> None:
        """Pass scenario and target information to the agent."""
        agent = RecordingAgent("recon")
        workflow = SimulationWorkflow(agents={"recon": agent})
        scenario = create_scenario()
        request = create_request()

        workflow.execute_step(
            scenario,
            scenario.steps[0],
            request,
            100,
        )

        context = agent.contexts[0]

        assert context.agent_id == "recon"
        assert context.scenario_id == "test-scenario"
        assert context.target == "test-target"
