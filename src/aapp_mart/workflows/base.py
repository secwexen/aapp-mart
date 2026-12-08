"""Base contracts for application workflows."""

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any

from aapp_mart.engine.contracts import SimulationRequest
from aapp_mart.simulation.scenario import SimulationScenario
from aapp_mart.simulation.step import SimulationStep


class BaseWorkflow(ABC):  # pylint: disable=too-few-public-methods
    """Define the base contract for simulation workflows."""

    @abstractmethod
    def execute_step(
        self,
        scenario: SimulationScenario,
        step: SimulationStep,
        request: SimulationRequest,
        step_seed: int,
    ) -> Mapping[str, Any]:
        """Execute a workflow step and return its result."""
        raise NotImplementedError
