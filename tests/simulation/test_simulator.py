"""Tests for the simulation execution module."""

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

import pytest

from aapp_mart.engine.contracts import (
    ComponentName,
    ExecutionRequest,
    ExecutionStatus,
    SimulationRequest,
    new_contract_metadata,
)
from aapp_mart.engine.utils import derive_seed
from aapp_mart.simulation import result as simulation_result_module
from aapp_mart.simulation.registry import SimulationScenarioRegistry
from aapp_mart.simulation.result import SimulationResult
from aapp_mart.simulation.scenario import SimulationScenario
from aapp_mart.simulation.simulator import Simulator
from aapp_mart.simulation.state import SimulationState
from aapp_mart.simulation.step import SimulationStep


class RecordingStepExecutor:  # pylint: disable=too-few-public-methods
    """Record executed steps and return actual execution events."""

    def __init__(self) -> None:
        self.executed_steps: list[str] = []
        self.received_requests: list[SimulationRequest] = []
        self.received_seeds: list[int] = []

    def validate_scenario(
        self,
        scenario: SimulationScenario,
        steps: tuple[SimulationStep, ...],
    ) -> None:
        """Accept scenarios in executor-focused tests."""
        del scenario, steps

    def execute_step(
        self,
        scenario: SimulationScenario,
        step: SimulationStep,
        request: SimulationRequest,
        step_seed: int,
    ) -> Mapping[str, Any]:
        """Execute a step and return its recorded event."""
        self.executed_steps.append(step.step_id)
        self.received_requests.append(request)
        self.received_seeds.append(step_seed)

        return {
            "scenario_id": scenario.scenario_id,
            "step_id": step.step_id,
            "action": step.action,
            "target": request.target,
            "status": "completed",
            "seed": step_seed,
        }


def create_scenario() -> SimulationScenario:
    """Create a scenario containing explicitly defined steps."""
    return SimulationScenario(
        scenario_id="scenario-001",
        name="Test Scenario",
        description="Simulator execution test",
        parameters={"environment": "test"},
        steps=(
            SimulationStep(
                step_id="step-001",
                name="Discovery",
                action="discovery",
            ),
            SimulationStep(
                step_id="step-002",
                name="Validation",
                action="validation",
            ),
        ),
    )


def create_three_step_scenario() -> SimulationScenario:
    """Create a scenario containing three sequential steps."""
    return SimulationScenario(
        scenario_id="scenario-three-steps",
        name="Three Step Scenario",
        description="Simulation failure handling test",
        steps=(
            SimulationStep(
                step_id="step-001",
                name="Discovery",
                action="discovery",
            ),
            SimulationStep(
                step_id="step-002",
                name="Validation",
                action="validation",
            ),
            SimulationStep(
                step_id="step-003",
                name="Privilege Escalation",
                action="privilege_escalation",
            ),
        ),
    )


def create_request(
    seed: int = 17,
    scenario: str = "scenario-001",
) -> SimulationRequest:
    """Create a simulation request."""
    return SimulationRequest(
        scenario=scenario,
        target="test-target",
        parameters={"environment": "test"},
        metadata=new_contract_metadata("correlation-001"),
        seed=seed,
    )


def create_simulator(
    scenario: SimulationScenario,
    executor: RecordingStepExecutor,
) -> Simulator:
    """Create a simulator with a registered scenario."""
    registry = SimulationScenarioRegistry()
    registry.register(scenario)

    return Simulator(
        registry=registry,
        step_executor=executor,
    )


def test_simulator_resolves_registered_scenario() -> None:
    """Verify that the simulator resolves a scenario from the registry."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    result = simulator.simulate(create_request())

    assert result.scenario == scenario.scenario_id


def test_simulator_executes_steps_in_defined_order() -> None:
    """Verify that scenario steps execute in their declared order."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    simulator.simulate(create_request())

    assert executor.executed_steps == [
        "step-001",
        "step-002",
    ]


def test_simulator_collects_actual_execution_events() -> None:
    """Verify that actual executor outputs appear in the result."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    result = simulator.simulate(create_request())

    assert list(result.events) == [
        {
            "scenario_id": "scenario-001",
            "step_id": "step-001",
            "action": "discovery",
            "target": "test-target",
            "status": "completed",
            "seed": derive_seed(17, "scenario-001:step-001"),
        },
        {
            "scenario_id": "scenario-001",
            "step_id": "step-002",
            "action": "validation",
            "target": "test-target",
            "status": "completed",
            "seed": derive_seed(17, "scenario-001:step-002"),
        },
    ]


def test_simulator_passes_request_to_executor() -> None:
    """Verify that the original simulation request reaches every step."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)
    request = create_request()

    simulator.simulate(request)

    assert len(executor.received_requests) == 2
    assert all(received is request for received in executor.received_requests)
    assert all(received.target == "test-target" for received in executor.received_requests)
    assert all(received.parameters == {"environment": "test"} for received in executor.received_requests)


def test_simulator_derives_deterministic_step_seeds() -> None:
    """Verify that equivalent requests produce identical step seeds."""
    scenario = create_scenario()

    first_executor = RecordingStepExecutor()
    first_simulator = create_simulator(scenario, first_executor)
    first_simulator.simulate(create_request(seed=17))

    second_executor = RecordingStepExecutor()
    second_simulator = create_simulator(scenario, second_executor)
    second_simulator.simulate(create_request(seed=17))

    assert first_executor.received_seeds == second_executor.received_seeds


def test_simulator_derives_different_seeds_for_different_steps() -> None:
    """Verify that different step namespaces produce different seeds."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    simulator.simulate(create_request(seed=17))

    assert executor.received_seeds == [
        derive_seed(17, "scenario-001:step-001"),
        derive_seed(17, "scenario-001:step-002"),
    ]
    assert executor.received_seeds[0] != executor.received_seeds[1]


def test_simulator_uses_different_seed_for_different_base_seed() -> None:
    """Verify that changing the base seed changes step seeds."""
    scenario = create_scenario()

    first_executor = RecordingStepExecutor()
    first_simulator = create_simulator(scenario, first_executor)
    first_simulator.simulate(create_request(seed=17))

    second_executor = RecordingStepExecutor()
    second_simulator = create_simulator(scenario, second_executor)
    second_simulator.simulate(create_request(seed=99))

    assert first_executor.received_seeds != second_executor.received_seeds


def test_simulator_transitions_to_completed_state() -> None:
    """Verify that successful execution completes the simulator."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    simulator.simulate(create_request())

    assert simulator.state == SimulationState.COMPLETED


def test_simulator_transitions_to_failed_state() -> None:
    """Verify that executor failures update the simulator state."""

    # pylint: disable-next=too-few-public-methods
    class FailingStepExecutor:
        """Raise an error when a simulation step executes."""

        def validate_scenario(
            self,
            scenario: SimulationScenario,
            steps: tuple[SimulationStep, ...],
        ) -> None:
            """Accept scenarios before simulating execution failure."""
            del scenario, steps

        def execute_step(
            self,
            scenario: SimulationScenario,
            step: SimulationStep,
            request: SimulationRequest,
            step_seed: int,
        ) -> Mapping[str, Any]:
            """Simulate an execution failure."""
            del scenario, step, request, step_seed
            raise RuntimeError("Step execution failed.")

    scenario = create_scenario()
    registry = SimulationScenarioRegistry()
    registry.register(scenario)

    simulator = Simulator(
        registry=registry,
        step_executor=FailingStepExecutor(),
    )

    with pytest.raises(RuntimeError, match="Step execution failed."):
        simulator.simulate(create_request())

    assert simulator.state == SimulationState.FAILED


def test_simulator_executes_empty_scenario() -> None:
    """Verify that an empty scenario completes without executing steps."""
    scenario = SimulationScenario(
        scenario_id="scenario-empty",
        name="Empty Scenario",
    )
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    request = SimulationRequest(
        scenario="scenario-empty",
        target="test-target",
        parameters={},
        metadata=new_contract_metadata("correlation-empty"),
        seed=17,
    )

    result = simulator.simulate(request)

    assert result.events == ()
    assert result.summary["total_steps"] == 0
    assert result.summary["completed_steps"] == 0
    assert not executor.executed_steps


def test_simulator_execution_returns_successful_engine_result() -> None:
    """Verify that MART execution returns a successful ENGINE result."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    request = ExecutionRequest(
        component=ComponentName.MART,
        operation="simulate",
        payload={
            "scenario": "scenario-001",
            "target": "test-target",
            "parameters": {"environment": "test"},
        },
        metadata=new_contract_metadata("engine-test-001"),
        deterministic=True,
        seed=17,
    )

    result = simulator.execute(request)

    assert result.component == ComponentName.MART
    assert result.status == ExecutionStatus.SUCCEEDED
    assert result.output["scenario"] == "scenario-001"
    assert len(result.output["events"]) == 2


def test_simulator_execution_marks_result_as_not_verified() -> None:
    """Verify that simulation results are explicitly marked as unverified."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    request = ExecutionRequest(
        component=ComponentName.MART,
        operation="simulate",
        payload={
            "scenario": "scenario-001",
            "target": "test-target",
            "parameters": {"environment": "test"},
        },
        metadata=new_contract_metadata("verification-test-001"),
        deterministic=True,
        seed=17,
    )

    result = simulator.execute(request)

    assert result.status == ExecutionStatus.SUCCEEDED
    assert result.output["result_kind"] == "simulation_result"
    assert result.output["verification_status"] == "not_verified"
    assert result.output["verification_scope"] == "offline_simulation_only"


def test_simulator_execution_preserves_engine_execution_id() -> None:
    """Verify that MART execution preserves the ENGINE execution ID."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    request = ExecutionRequest(
        component=ComponentName.MART,
        operation="simulate",
        payload={
            "scenario": "scenario-001",
            "target": "test-target",
            "parameters": {},
        },
        metadata=new_contract_metadata("execution-id-test"),
        deterministic=True,
        seed=17,
    )

    result = simulator.execute(request)

    assert result.execution_id == request.execution_id


def test_simulator_stops_after_intermediate_step_failure() -> None:
    """Verify that later steps do not execute after a step failure."""

    # pylint: disable-next=too-few-public-methods
    class FailingOnSecondStepExecutor(RecordingStepExecutor):
        """Fail on the second step and record attempted execution."""

        def execute_step(
            self,
            scenario: SimulationScenario,
            step: SimulationStep,
            request: SimulationRequest,
            step_seed: int,
        ) -> Mapping[str, Any]:
            """Execute the first step and fail on the second."""
            if step.step_id == "step-002":
                self.executed_steps.append(step.step_id)
                raise RuntimeError("Second step failed.")

            return super().execute_step(
                scenario,
                step,
                request,
                step_seed,
            )

    scenario = create_three_step_scenario()
    executor = FailingOnSecondStepExecutor()
    simulator = create_simulator(scenario, executor)

    with pytest.raises(RuntimeError, match="Second step failed."):
        simulator.simulate(create_request(scenario="scenario-three-steps"))

    assert executor.executed_steps == ["step-001", "step-002"]
    assert simulator.state == SimulationState.FAILED


def test_simulator_transitions_to_failed_when_scenario_is_missing() -> None:
    """Verify that a missing scenario fails the simulation lifecycle."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    with pytest.raises(KeyError, match="Scenario not found"):
        simulator.simulate(create_request(scenario="missing-scenario"))

    assert simulator.state == SimulationState.FAILED
    assert not executor.executed_steps


def test_simulator_can_execute_again_after_failure() -> None:
    """Verify that a failed simulator instance can execute a new request."""

    # pylint: disable-next=too-few-public-methods
    class FailOnceExecutor(RecordingStepExecutor):
        """Fail on the first attempt and succeed on subsequent attempts."""

        def __init__(self) -> None:
            super().__init__()
            self.should_fail = True

        def execute_step(
            self,
            scenario: SimulationScenario,
            step: SimulationStep,
            request: SimulationRequest,
            step_seed: int,
        ) -> Mapping[str, Any]:
            """Fail once, then delegate to the recording executor."""
            if self.should_fail:
                self.should_fail = False
                self.executed_steps.append(step.step_id)
                raise RuntimeError("Temporary execution failure.")

            return super().execute_step(
                scenario,
                step,
                request,
                step_seed,
            )

    scenario = create_scenario()
    executor = FailOnceExecutor()
    simulator = create_simulator(scenario, executor)

    with pytest.raises(RuntimeError, match="Temporary execution failure."):
        simulator.simulate(create_request())

    assert simulator.state is SimulationState.FAILED

    result = simulator.simulate(create_request())

    assert result.scenario == scenario.scenario_id
    assert simulator.state.name == "COMPLETED"
    assert executor.executed_steps == [
        "step-001",
        "step-001",
        "step-002",
    ]


def test_simulator_returns_failed_engine_result_on_step_error() -> None:
    """Verify that step failures become failed ENGINE execution results."""

    # pylint: disable-next=too-few-public-methods
    class FailingStepExecutor:
        """Always fail when a simulation step executes."""

        def validate_scenario(
            self,
            scenario: SimulationScenario,
            steps: tuple[SimulationStep, ...],
        ) -> None:
            """Accept scenarios before simulating execution failure."""
            del scenario, steps

        def execute_step(
            self,
            scenario: SimulationScenario,
            step: SimulationStep,
            request: SimulationRequest,
            step_seed: int,
        ) -> Mapping[str, Any]:
            """Raise a controlled simulation execution error."""
            del scenario, step, request, step_seed
            raise RuntimeError("MART simulation failed.")

    scenario = create_scenario()
    registry = SimulationScenarioRegistry()
    registry.register(scenario)

    simulator = Simulator(
        registry=registry,
        step_executor=FailingStepExecutor(),
    )

    request = ExecutionRequest(
        component=ComponentName.MART,
        operation="simulate",
        payload={
            "scenario": "scenario-001",
            "target": "test-target",
            "parameters": {},
        },
        metadata=new_contract_metadata("failed-engine-test"),
        deterministic=True,
        seed=17,
    )

    result = simulator.execute(request)

    assert result.execution_id == request.execution_id
    assert result.component == ComponentName.MART
    assert result.status == ExecutionStatus.FAILED
    assert result.error is not None
    assert result.error["type"] == "RuntimeError"
    assert result.error["message"] == "MART simulation failed."
    assert simulator.state == SimulationState.FAILED


def test_simulator_uses_random_seed_when_nondeterministic(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Use a generated base seed for nondeterministic simulations."""
    executor = RecordingStepExecutor()
    scenario = create_scenario()
    simulator = create_simulator(scenario, executor)

    def fixed_randbits(bits: int) -> int:
        assert bits == 64
        return 12345

    monkeypatch.setattr(
        "aapp_mart.simulation.simulator.randbits",
        fixed_randbits,
    )

    request = replace(create_request(), deterministic=False)

    result = simulator.simulate(request)

    expected_seeds = [derive_seed(12345, f"{scenario.scenario_id}:{step.step_id}") for step in scenario.steps]

    assert simulator.state == SimulationState.COMPLETED
    assert executor.received_seeds == expected_seeds
    assert len(result.events) == len(scenario.steps)


@pytest.mark.parametrize(
    ("component", "operation", "payload", "expected_message"),
    [
        (
            ComponentName.AAPP,
            "simulate",
            {
                "scenario": "scenario-001",
                "target": "test-target",
                "parameters": {},
            },
            "Execution request component must be MART.",
        ),
        (
            ComponentName.MART,
            "predict",
            {
                "scenario": "scenario-001",
                "target": "test-target",
                "parameters": {},
            },
            "Unsupported MART operation.",
        ),
        (
            ComponentName.MART,
            "simulate",
            {
                "scenario": 123,
                "target": "test-target",
                "parameters": {},
            },
            "MART simulation scenario must be a string.",
        ),
        (
            ComponentName.MART,
            "simulate",
            {
                "scenario": "scenario-001",
                "target": None,
                "parameters": {},
            },
            "MART simulation target must be a string.",
        ),
        (
            ComponentName.MART,
            "simulate",
            {
                "scenario": "scenario-001",
                "target": "test-target",
                "parameters": [],
            },
            "MART simulation parameters must be a mapping.",
        ),
    ],
)
def test_simulator_rejects_invalid_execution_requests(
    component: ComponentName,
    operation: str,
    payload: dict[str, Any],
    expected_message: str,
) -> None:
    """Reject invalid component, operation, and simulation payloads."""
    scenario = create_scenario()
    executor = RecordingStepExecutor()
    simulator = create_simulator(scenario, executor)

    request = ExecutionRequest(
        component=component,
        operation=operation,
        payload=payload,
        metadata=new_contract_metadata("invalid-request-test"),
        deterministic=True,
        seed=17,
    )

    result = simulator.execute(request)

    assert result.status is ExecutionStatus.FAILED
    assert result.component is ComponentName.MART
    assert result.execution_id == request.execution_id
    assert result.error is not None
    assert result.error["type"] == "ValueError"
    assert result.error["message"] == expected_message
    assert simulator.state is SimulationState.PENDING
    assert not executor.executed_steps


def test_simulator_component_name_is_mart() -> None:
    """Expose MART as the simulator component."""
    simulator = create_simulator(
        create_scenario(),
        RecordingStepExecutor(),
    )

    assert simulator.component_name is ComponentName.MART


def test_simulation_result_is_publicly_exported() -> None:
    """Verify that SimulationResult is exposed by the result module."""
    assert simulation_result_module.SimulationResult is SimulationResult
    assert simulation_result_module.__all__ == ["SimulationResult"]
