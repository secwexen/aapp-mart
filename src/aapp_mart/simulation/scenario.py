"""Simulation scenario definitions."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, cast

from aapp_mart.simulation.step import SimulationStep
from aapp_mart.simulation.validation import create_parameters, validate_parameters, validate_string


def _validate_step(value: object) -> SimulationStep:
    """Validate and return an individual simulation step."""
    if not isinstance(value, SimulationStep):
        raise ValueError("Every scenario step must be a SimulationStep.")

    return value


def _validate_steps(value: object) -> tuple[SimulationStep, ...]:
    """Validate and return scenario steps."""
    error_message = "Scenario steps must be an iterable of SimulationStep."

    if isinstance(value, (str, bytes)):
        raise ValueError(error_message)

    if not isinstance(value, Iterable):
        raise ValueError(error_message)

    raw_steps = cast(Iterable[object], value)
    steps = tuple(_validate_step(step) for step in raw_steps)

    step_ids = [step.step_id for step in steps]

    if len(step_ids) != len(set(step_ids)):
        raise ValueError("Duplicate simulation step IDs.")

    return steps


@dataclass(frozen=True, slots=True)
class SimulationScenario:
    """Immutable definition of a simulation scenario."""

    scenario_id: str
    name: str
    description: str = ""
    parameters: Mapping[str, Any] = field(default_factory=create_parameters)
    steps: tuple[SimulationStep, ...] = ()

    def __post_init__(self) -> None:
        """Validate and protect scenario data."""
        validate_string(
            self.scenario_id,
            "Scenario ID",
            allow_empty=False,
        )
        validate_string(
            self.name,
            "Scenario name",
            allow_empty=False,
        )
        validate_string(
            self.description,
            "Scenario description",
        )

        parameters = validate_parameters(
            self.parameters,
            "Scenario parameters",
        )
        steps = _validate_steps(self.steps)

        object.__setattr__(
            self,
            "parameters",
            MappingProxyType(dict(parameters)),
        )
        object.__setattr__(self, "steps", steps)
