"""Tests for the MART lateral movement simulation agent."""

from typing import Any

import pytest

from aapp_mart.agents.lateral_movement import LateralMovementAgent
from aapp_mart.mart.behavior import AgentBehaviorResult, AgentContext
from aapp_mart.mart.state import AgentState

INVALID_COLLECTIONS: tuple[Any, ...] = (
    None,
    "invalid",
    123,
    {},
    set[Any](),
)

INVALID_RELATIONSHIPS: tuple[Any, ...] = (
    None,
    "invalid",
    123,
    [],
    (),
)

INVALID_ENDPOINTS: tuple[dict[str, Any], ...] = (
    {},
    {"source": "server-01"},
    {"destination": "server-02"},
    {"source": None, "destination": "server-02"},
    {"source": "server-01", "destination": None},
    {"source": 123, "destination": "server-02"},
    {"source": "server-01", "destination": 456},
    {"source": "", "destination": "server-02"},
    {"source": "server-01", "destination": ""},
    {"source": " ", "destination": "server-02"},
    {"source": "server-01", "destination": " "},
)


def create_context(
    relationships: Any,
    agent_id: str = "lateral_movement",
) -> AgentContext:
    """Create a lateral movement agent context."""
    return AgentContext(
        agent_id=agent_id,
        scenario_id="lateral-movement-test-scenario",
        target="authorized-lab",
        parameters={"relationships": relationships},
    )


class TestLateralMovementAgentInitialization:
    """Test lateral movement agent initialization."""

    def test_default_agent_id(self) -> None:
        """Verify the default agent identifier."""
        agent = LateralMovementAgent()

        assert agent.agent_id == "lateral_movement"

    def test_custom_agent_id(self) -> None:
        """Verify that a custom agent identifier is preserved."""
        agent = LateralMovementAgent(agent_id="custom-lateral-movement")

        assert agent.agent_id == "custom-lateral-movement"

    def test_initial_state_is_idle(self) -> None:
        """Verify that the initial state is IDLE."""
        agent = LateralMovementAgent()

        assert agent.state == AgentState.IDLE


class TestLateralMovementAgentExecution:
    """Test lateral movement agent execution."""

    def test_successful_execution_returns_behavior_result(self) -> None:
        """Verify successful execution returns an agent behavior result."""
        agent = LateralMovementAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source": "server-01",
                        "destination": "server-02",
                    }
                ]
            )
        )

        assert isinstance(result, AgentBehaviorResult)
        assert result.agent_id == "lateral_movement"
        assert result.state == AgentState.COMPLETED
        assert agent.state == AgentState.COMPLETED

    def test_valid_relationships_generate_movement_paths(self) -> None:
        """Verify valid relationships generate normalized movement paths."""
        agent = LateralMovementAgent()

        relationships = [
            {
                "source": "server-01",
                "destination": "server-02",
            },
            {
                "source": "server-02",
                "destination": "server-03",
            },
        ]

        result = agent.execute(create_context(relationships))

        assert result.output["movement_paths"] == [
            {
                "source": "server-01",
                "destination": "server-02",
            },
            {
                "source": "server-02",
                "destination": "server-03",
            },
        ]
        assert result.output["path_count"] == 2
        assert result.output["invalid_relationship_count"] == 0
        assert result.output["invalid_relationships"] == []

    def test_endpoint_whitespace_is_normalized(self) -> None:
        """Verify source and destination whitespace is stripped."""
        agent = LateralMovementAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source": "  server-01  ",
                        "destination": "  server-02  ",
                    }
                ]
            )
        )

        assert result.output["movement_paths"] == [
            {
                "source": "server-01",
                "destination": "server-02",
            }
        ]

    def test_empty_relationship_list_is_supported(self) -> None:
        """Verify an empty relationship list produces no paths."""
        agent = LateralMovementAgent()

        result = agent.execute(create_context([]))

        assert result.output["movement_paths"] == []
        assert result.output["path_count"] == 0
        assert result.output["invalid_relationship_count"] == 0
        assert result.output["invalid_relationships"] == []

    def test_relationship_tuple_is_supported(self) -> None:
        """Verify tuple input is accepted."""
        agent = LateralMovementAgent()

        relationships = (
            {
                "source": "server-01",
                "destination": "server-02",
            },
        )

        result = agent.execute(create_context(relationships))

        assert result.output["path_count"] == 1

    def test_execution_preserves_context_information(self) -> None:
        """Verify scenario and target information is preserved."""
        agent = LateralMovementAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source": "server-01",
                        "destination": "server-02",
                    }
                ]
            )
        )

        assert result.output["scenario_id"] == ("lateral-movement-test-scenario")
        assert result.output["target"] == "authorized-lab"

    def test_custom_agent_id_is_preserved_in_output(self) -> None:
        """Verify the configured agent identifier appears in output."""
        agent = LateralMovementAgent(agent_id="custom-agent")

        result = agent.execute(
            create_context(
                [
                    {
                        "source": "server-01",
                        "destination": "server-02",
                    }
                ],
                agent_id="custom-agent",
            )
        )

        assert result.output["agent_id"] == "custom-agent"

    def test_mismatched_agent_id_is_rejected(self) -> None:
        """Verify a mismatched context agent identifier is rejected."""
        agent = LateralMovementAgent()

        with pytest.raises(ValueError):
            agent.execute(
                create_context(
                    [],
                    agent_id="discovery",
                )
            )

        assert agent.state == AgentState.IDLE


class TestLateralMovementAgentValidation:
    """Test relationship validation behavior."""

    @pytest.mark.parametrize(
        "relationships",
        INVALID_COLLECTIONS,
    )
    def test_invalid_relationship_collection_is_rejected(
        self,
        relationships: Any,
    ) -> None:
        """Verify invalid relationship collections raise ValueError."""
        agent = LateralMovementAgent()

        with pytest.raises(ValueError, match="relationships list or tuple"):
            agent.execute(create_context(relationships))

        assert agent.state == AgentState.FAILED

    @pytest.mark.parametrize(
        "relationship",
        INVALID_RELATIONSHIPS,
    )
    def test_non_mapping_relationship_is_reported(
        self,
        relationship: Any,
    ) -> None:
        """Verify non-mapping relationship records are reported."""
        agent = LateralMovementAgent()

        result = agent.execute(create_context([relationship]))

        assert result.output["path_count"] == 0
        assert result.output["invalid_relationship_count"] == 1
        assert result.output["invalid_relationships"] == [
            {
                "index": 0,
                "reason": "Relationship must be a mapping.",
            }
        ]

    @pytest.mark.parametrize(
        "relationship",
        INVALID_ENDPOINTS,
    )
    def test_invalid_relationship_endpoints_are_reported(
        self,
        relationship: dict[str, Any],
    ) -> None:
        """Verify missing or invalid endpoints are reported."""
        agent = LateralMovementAgent()

        result = agent.execute(create_context([relationship]))

        assert result.output["path_count"] == 0
        assert result.output["invalid_relationship_count"] == 1
        assert result.output["invalid_relationships"][0]["index"] == 0
        assert result.output["invalid_relationships"][0]["reason"] == (
            "Relationship requires non-empty source and destination identifiers."
        )

    def test_invalid_relationship_does_not_discard_valid_paths(self) -> None:
        """Verify valid paths are retained alongside invalid records."""
        agent = LateralMovementAgent()

        relationships: list[Any] = [
            {
                "source": "server-01",
                "destination": "server-02",
            },
            None,
            {
                "source": "server-02",
                "destination": "server-03",
            },
        ]

        result = agent.execute(create_context(relationships))

        assert result.output["path_count"] == 2
        assert result.output["invalid_relationship_count"] == 1

    def test_invalid_relationship_indexes_are_preserved(self) -> None:
        """Verify invalid relationship indexes match input positions."""
        agent = LateralMovementAgent()

        relationships: list[Any] = [
            {
                "source": "server-01",
                "destination": "server-02",
            },
            None,
            {},
            {
                "source": "server-03",
                "destination": "server-04",
            },
        ]

        result = agent.execute(create_context(relationships))

        invalid_relationships = result.output["invalid_relationships"]

        assert [item["index"] for item in invalid_relationships] == [1, 2]


class TestLateralMovementAgentSecurityBoundaries:
    """Test lateral movement agent security boundaries."""

    def test_simulation_mode_is_offline(self) -> None:
        """Verify the agent operates in offline modeling mode."""
        agent = LateralMovementAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source": "server-01",
                        "destination": "server-02",
                    }
                ]
            )
        )

        assert result.output["simulation_mode"] == ("offline_relationship_modeling")

    def test_network_activity_is_disabled(self) -> None:
        """Verify that no network activity is performed."""
        agent = LateralMovementAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source": "server-01",
                        "destination": "server-02",
                    }
                ]
            )
        )

        assert result.output["network_activity"] is False

    def test_credential_usage_is_disabled(self) -> None:
        """Verify that no credentials are used."""
        agent = LateralMovementAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source": "server-01",
                        "destination": "server-02",
                    }
                ]
            )
        )

        assert result.output["credential_usage"] is False

    def test_result_is_not_a_verified_finding(self) -> None:
        """Verify that modeled paths are not marked as verified findings."""
        agent = LateralMovementAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source": "server-01",
                        "destination": "server-02",
                    }
                ]
            )
        )

        assert result.output["result_kind"] == "simulation_path"
        assert result.output["verification_status"] == "not_verified"
