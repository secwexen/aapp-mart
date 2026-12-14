"""Tests for simulation scenario definitions and validation helpers."""

from collections.abc import Mapping
from typing import Any, cast

import pytest

from aapp_mart.simulation.scenario import SimulationScenario
from aapp_mart.simulation.step import SimulationStep
from aapp_mart.simulation.validation import create_parameters, validate_parameters, validate_string


def create_step(
    step_id: str = "step-001",
) -> SimulationStep:
    """Create a valid simulation step."""
    return SimulationStep(
        step_id=step_id,
        name="Discovery",
        action="discovery",
    )


def test_create_parameters_returns_empty_dictionary() -> None:
    """Verify that create_parameters returns an empty dictionary."""
    parameters = create_parameters()

    assert not parameters
    assert isinstance(parameters, dict)


def test_create_parameters_returns_independent_dictionaries() -> None:
    """Verify that each call creates an independent dictionary."""
    first = create_parameters()
    second = create_parameters()

    first["environment"] = "test"

    assert not second


def test_validate_string_accepts_valid_string() -> None:
    """Verify that valid strings pass validation."""
    validate_string("scenario-001", "Scenario ID", allow_empty=False)


def test_validate_string_accepts_empty_string_by_default() -> None:
    """Verify that empty strings are accepted by default."""
    validate_string("", "Scenario description")


@pytest.mark.parametrize("value", [None, 123, [], {}])
def test_validate_string_rejects_non_string_values(
    value: object,
) -> None:
    """Verify that non-string values are rejected."""
    with pytest.raises(ValueError, match="must be a string"):
        validate_string(value, "Scenario ID")


@pytest.mark.parametrize("value", ["", "   ", "\t\n"])
def test_validate_string_rejects_empty_required_strings(
    value: str,
) -> None:
    """Verify that empty required strings are rejected."""
    with pytest.raises(ValueError, match="cannot be empty"):
        validate_string(
            value,
            "Scenario ID",
            allow_empty=False,
        )


def test_validate_parameters_accepts_mapping() -> None:
    """Verify that valid mappings pass parameter validation."""
    parameters: Mapping[str, Any] = {"environment": "test"}

    result = validate_parameters(parameters, "Scenario parameters")

    assert result is parameters


@pytest.mark.parametrize("value", [None, [], "invalid", 123])
def test_validate_parameters_rejects_non_mapping_values(
    value: object,
) -> None:
    """Verify that non-mapping parameter values are rejected."""
    with pytest.raises(ValueError, match="must be a mapping"):
        validate_parameters(value, "Scenario parameters")


def test_scenario_accepts_valid_definition() -> None:
    """Verify that a valid scenario can be created."""
    scenario = SimulationScenario(
        scenario_id="scenario-001",
        name="Test Scenario",
        description="Scenario validation test",
        parameters={"environment": "test"},
        steps=(create_step(),),
    )

    assert scenario.scenario_id == "scenario-001"
    assert scenario.name == "Test Scenario"
    assert scenario.description == "Scenario validation test"
    assert scenario.parameters["environment"] == "test"
    assert len(scenario.steps) == 1


@pytest.mark.parametrize(
    ("scenario_id", "name"),
    [
        ("", "Test Scenario"),
        ("   ", "Test Scenario"),
        ("scenario-001", ""),
        ("scenario-001", "   "),
    ],
)
def test_scenario_rejects_empty_required_fields(
    scenario_id: str,
    name: str,
) -> None:
    """Verify that required scenario fields cannot be empty."""
    with pytest.raises(ValueError):
        SimulationScenario(
            scenario_id=scenario_id,
            name=name,
        )


@pytest.mark.parametrize(
    ("field_name", "value"),
    [
        ("scenario_id", 123),
        ("name", None),
        ("description", 123),
    ],
)
def test_scenario_rejects_non_string_fields(
    field_name: str,
    value: object,
) -> None:
    """Verify that scenario text fields must be strings."""
    arguments: dict[str, Any] = {
        "scenario_id": "scenario-001",
        "name": "Test Scenario",
    }
    arguments[field_name] = value

    with pytest.raises(ValueError, match="must be a string"):
        SimulationScenario(**arguments)


def test_scenario_rejects_non_mapping_parameters() -> None:
    """Verify that scenario parameters must be a mapping."""
    with pytest.raises(ValueError, match="must be a mapping"):
        SimulationScenario(
            scenario_id="scenario-001",
            name="Test Scenario",
            parameters=[],  # type: ignore[arg-type]
        )


@pytest.mark.parametrize("steps", ["invalid", b"invalid", 123])
def test_scenario_rejects_invalid_step_collections(
    steps: object,
) -> None:
    """Verify that invalid step collections are rejected."""
    with pytest.raises(ValueError, match="Scenario steps"):
        SimulationScenario(
            scenario_id="scenario-001",
            name="Test Scenario",
            steps=steps,  # type: ignore[arg-type]
        )


def test_scenario_rejects_invalid_step_objects() -> None:
    """Verify that every scenario step must be a SimulationStep."""
    with pytest.raises(
        ValueError,
        match="Every scenario step must be a SimulationStep",
    ):
        SimulationScenario(
            scenario_id="scenario-001",
            name="Test Scenario",
            steps=(object(),),  # type: ignore[arg-type]
        )


def test_scenario_rejects_duplicate_step_ids() -> None:
    """Verify that duplicate step IDs are rejected."""
    with pytest.raises(
        ValueError,
        match="Duplicate simulation step IDs",
    ):
        SimulationScenario(
            scenario_id="scenario-001",
            name="Test Scenario",
            steps=(
                create_step("duplicate"),
                create_step("duplicate"),
            ),
        )


def test_scenario_converts_iterable_steps_to_tuple() -> None:
    """Verify that iterable steps are stored as an immutable tuple."""
    steps = (create_step(step_id) for step_id in ("step-001", "step-002"))

    scenario = SimulationScenario(
        scenario_id="scenario-001",
        name="Test Scenario",
        steps=cast(tuple[SimulationStep, ...], steps),
    )

    assert isinstance(scenario.steps, tuple)
    assert [step.step_id for step in scenario.steps] == [
        "step-001",
        "step-002",
    ]


def test_scenario_copies_parameter_mapping() -> None:
    """Verify that external changes do not modify scenario parameters."""
    parameters = {"environment": "test"}

    scenario = SimulationScenario(
        scenario_id="scenario-001",
        name="Test Scenario",
        parameters=parameters,
    )

    parameters["environment"] = "production"

    assert scenario.parameters["environment"] == "test"
