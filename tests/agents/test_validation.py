"""Tests for the MART validation agent."""

from typing import Any

import pytest

from aapp_mart.agents.validation import ValidationAgent
from aapp_mart.mart.behavior import AgentBehaviorResult, AgentContext
from aapp_mart.mart.state import AgentState

INVALID_COLLECTIONS: tuple[Any, ...] = (
    None,
    "invalid",
    123,
    {},
    set[Any](),
)

INVALID_OBSERVATIONS: tuple[Any, ...] = (
    None,
    "invalid",
    123,
    [],
    (),
)


def create_context(
    observations: Any,
    agent_id: str = "validation",
) -> AgentContext:
    """Create a validation agent context."""
    return AgentContext(
        agent_id=agent_id,
        scenario_id="validation-test-scenario",
        target="authorized-lab",
        parameters={"observations": observations},
    )


class TestValidationAgentInitialization:
    """Test validation agent initialization."""

    def test_default_agent_id(self) -> None:
        """Verify the default agent identifier."""
        agent = ValidationAgent()

        assert agent.agent_id == "validation"

    def test_custom_agent_id(self) -> None:
        """Verify that a custom agent identifier is preserved."""
        agent = ValidationAgent(agent_id="custom-validation")

        assert agent.agent_id == "custom-validation"

    def test_initial_state_is_idle(self) -> None:
        """Verify that the initial state is IDLE."""
        agent = ValidationAgent()

        assert agent.state == AgentState.IDLE


class TestValidationAgentExecution:
    """Test validation agent execution."""

    def test_successful_execution_returns_behavior_result(self) -> None:
        """Verify successful execution returns a behavior result."""
        agent = ValidationAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert isinstance(result, AgentBehaviorResult)
        assert result.agent_id == "validation"
        assert result.state == AgentState.COMPLETED
        assert agent.state == AgentState.COMPLETED

    def test_valid_observations_are_accepted(self) -> None:
        """Verify structurally valid observations are accepted."""
        agent = ValidationAgent()

        observations: list[dict[str, Any]] = [
            {"asset": "server-01"},
            {"asset": "server-02"},
        ]

        result = agent.execute(create_context(observations))

        assert result.output["input_valid"] is True
        assert result.output["validated_count"] == 2
        assert result.output["invalid_count"] == 0
        assert result.output["invalid_observations"] == []

    def test_empty_observations_are_supported(self) -> None:
        """Verify an empty observation list is accepted."""
        agent = ValidationAgent()

        result = agent.execute(create_context([]))

        assert result.output["input_valid"] is True
        assert result.output["validated_count"] == 0
        assert result.output["invalid_count"] == 0
        assert result.output["invalid_observations"] == []

    def test_invalid_observations_are_reported(self) -> None:
        """Verify invalid observation records are reported."""
        agent = ValidationAgent()

        observations: list[Any] = [
            {"asset": "server-01"},
            {},
            {"asset": ""},
            {"asset": "server-02"},
        ]

        result = agent.execute(create_context(observations))

        assert result.output["input_valid"] is False
        assert result.output["validated_count"] == 2
        assert result.output["invalid_count"] == 2
        assert len(result.output["invalid_observations"]) == 2

    def test_invalid_observation_indexes_are_preserved(self) -> None:
        """Verify invalid observation indexes match input positions."""
        agent = ValidationAgent()

        observations: list[Any] = [
            {"asset": "server-01"},
            {},
            {"asset": "server-02"},
            {"asset": ""},
        ]

        result = agent.execute(create_context(observations))

        invalid_observations = result.output["invalid_observations"]

        assert [item["index"] for item in invalid_observations] == [1, 3]

    def test_non_mapping_observations_are_reported(self) -> None:
        """Verify non-mapping observation records are reported."""
        agent = ValidationAgent()

        result = agent.execute(create_context([None, "invalid", 123]))

        assert result.output["validated_count"] == 0
        assert result.output["invalid_count"] == 3

        assert result.output["invalid_observations"] == [
            {
                "index": 0,
                "reason": "Observation must be a mapping.",
            },
            {
                "index": 1,
                "reason": "Observation must be a mapping.",
            },
            {
                "index": 2,
                "reason": "Observation must be a mapping.",
            },
        ]

    def test_execution_preserves_context_information(self) -> None:
        """Verify scenario and target information is preserved."""
        agent = ValidationAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert result.output["scenario_id"] == "validation-test-scenario"
        assert result.output["target"] == "authorized-lab"

    def test_mismatched_agent_id_is_rejected(self) -> None:
        """Verify mismatched context agent identifiers are rejected."""
        agent = ValidationAgent()

        with pytest.raises(ValueError):
            agent.execute(
                create_context(
                    observations=[],
                    agent_id="discovery",
                )
            )

        assert agent.state == AgentState.IDLE


class TestValidationAgentInputErrors:
    """Test validation agent input error handling."""

    @pytest.mark.parametrize(
        "observations",
        INVALID_COLLECTIONS,
    )
    def test_invalid_observation_collection_is_rejected(
        self,
        observations: Any,
    ) -> None:
        """Verify invalid observation collections raise ValueError."""
        agent = ValidationAgent()

        with pytest.raises(
            ValueError,
            match="observations list or tuple",
        ):
            agent.execute(create_context(observations))

        assert agent.state == AgentState.FAILED

    @pytest.mark.parametrize(
        "observation",
        INVALID_OBSERVATIONS,
    )
    def test_invalid_observation_records_are_reported(
        self,
        observation: Any,
    ) -> None:
        """Verify invalid individual records are reported without aborting."""
        agent = ValidationAgent()

        result = agent.execute(create_context([observation]))

        assert result.state == AgentState.COMPLETED
        assert result.output["input_valid"] is False
        assert result.output["validated_count"] == 0
        assert result.output["invalid_count"] == 1


class TestValidationAgentSecurityBoundaries:
    """Test validation agent security boundaries."""

    def test_validation_scope_is_input_structure_only(self) -> None:
        """Verify validation is limited to input structure."""
        agent = ValidationAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert result.output["validation_scope"] == "input_structure_only"

    def test_network_activity_is_disabled(self) -> None:
        """Verify validation performs no network activity."""
        agent = ValidationAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert result.output["network_activity"] is False

    def test_result_is_not_a_verified_finding(self) -> None:
        """Verify validation does not establish verified findings."""
        agent = ValidationAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert result.output["result_kind"] == "simulation_validation"
        assert result.output["verification_status"] == "not_verified"
