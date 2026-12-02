"""Tests for shared workflow contracts."""

from collections.abc import Mapping
from inspect import isabstract
from typing import Any

import pytest

from aapp_mart.engine.contracts import SimulationRequest, new_contract_metadata
from aapp_mart.simulation.scenario import SimulationScenario
from aapp_mart.simulation.step import SimulationStep
from aapp_mart.workflows.base import BaseWorkflow
from aapp_mart.workflows.simulation import SimulationWorkflow


class ConcreteWorkflow(BaseWorkflow):  # pylint: disable=too-few-public-methods
    """Concrete implementation used to test the workflow contract."""

    def execute_step(
        self,
        scenario: SimulationScenario,
        step: SimulationStep,
        request: SimulationRequest,
        step_seed: int | None,
    ) -> Mapping[str, Any]:
        return {
            "scenario_id": scenario.scenario_id,
            "step_id": step.step_id,
            "target": request.target,
            "step_seed": step_seed,
        }


def instantiate_workflow() -> object:
    """Attempt to instantiate the abstract base workflow dynamically."""
    workflow_type = globals()["BaseWorkflow"]
    return workflow_type()


class TestBaseWorkflow:
    """Tests for the BaseWorkflow contract."""

    def test_base_workflow_is_abstract(self) -> None:
        """Verify that BaseWorkflow is abstract."""
        assert isabstract(BaseWorkflow)

    def test_base_workflow_cannot_be_instantiated(self) -> None:
        """Verify that abstract BaseWorkflow cannot be instantiated."""
        with pytest.raises(TypeError, match="abstract"):
            instantiate_workflow()

    def test_concrete_workflow_can_be_instantiated(self) -> None:
        """Verify that a concrete workflow can be instantiated."""
        workflow = ConcreteWorkflow()

        assert isinstance(workflow, BaseWorkflow)

    def test_execute_step_returns_expected_mapping(self) -> None:
        """Verify the concrete workflow step result."""
        workflow = ConcreteWorkflow()
        scenario = SimulationScenario(
            scenario_id="test-scenario",
            name="Test Scenario",
        )
        step = SimulationStep(
            step_id="step-1",
            name="Test Step",
        )
        request = SimulationRequest(
            scenario="test-scenario",
            target="test-target",
            parameters={},
            metadata=new_contract_metadata(),
        )

        result = workflow.execute_step(
            scenario=scenario,
            step=step,
            request=request,
            step_seed=123,
        )

        assert result == {
            "scenario_id": "test-scenario",
            "step_id": "step-1",
            "target": "test-target",
            "step_seed": 123,
        }

    def test_simulation_workflow_implements_base_workflow(self) -> None:
        """Verify SimulationWorkflow inherits BaseWorkflow."""
        assert issubclass(SimulationWorkflow, BaseWorkflow)
