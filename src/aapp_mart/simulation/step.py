"""Simulation step definitions."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any

from aapp_mart.simulation.validation import create_parameters, validate_parameters, validate_string


@dataclass(frozen=True, slots=True)
class SimulationStep:
    """Represent a single step in a simulation scenario."""

    step_id: str
    name: str
    description: str = ""
    action: str = ""
    parameters: Mapping[str, Any] = field(
        default_factory=create_parameters,
    )

    def __post_init__(self) -> None:
        """Validate and protect simulation step data."""
        validate_string(
            self.step_id,
            "Step ID",
            allow_empty=False,
        )
        validate_string(
            self.name,
            "Step name",
            allow_empty=False,
        )
        validate_string(
            self.description,
            "Step description",
        )
        validate_string(
            self.action,
            "Step action",
        )

        parameters = validate_parameters(
            self.parameters,
            "Step parameters",
        )

        object.__setattr__(
            self,
            "parameters",
            MappingProxyType(dict(parameters)),
        )
