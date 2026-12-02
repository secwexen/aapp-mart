"""Tests for the MART asset discovery agent."""

from typing import Any

import pytest

from aapp_mart.agents.discovery import DiscoveryAgent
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

INVALID_ASSETS: tuple[dict[str, Any], ...] = (
    {},
    {"asset": None},
    {"asset": 123},
    {"asset": ""},
    {"asset": " "},
    {"asset": "\t"},
)


def create_context(
    observations: Any,
    agent_id: str = "discovery",
) -> AgentContext:
    """Create a discovery agent context."""
    return AgentContext(
        agent_id=agent_id,
        scenario_id="discovery-test-scenario",
        target="authorized-lab",
        parameters={"observations": observations},
    )


class TestDiscoveryAgentInitialization:
    """Test discovery agent initialization."""

    def test_default_agent_id(self) -> None:
        """Verify the default agent ID."""
        agent = DiscoveryAgent()

        assert agent.agent_id == "discovery"

    def test_custom_agent_id(self) -> None:
        """Verify that a custom agent ID is preserved."""
        agent = DiscoveryAgent(agent_id="custom-discovery")

        assert agent.agent_id == "custom-discovery"

    def test_initial_state_is_idle(self) -> None:
        """Verify that the initial agent state is IDLE."""
        agent = DiscoveryAgent()

        assert agent.state == AgentState.IDLE


class TestDiscoveryAgentExecution:
    """Test discovery agent execution."""

    def test_successful_execution_returns_behavior_result(
        self,
    ) -> None:
        """Verify that successful execution returns a behavior result."""
        agent = DiscoveryAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert isinstance(result, AgentBehaviorResult)
        assert result.agent_id == "discovery"
        assert result.state == AgentState.COMPLETED
        assert agent.state == AgentState.COMPLETED

    def test_execution_preserves_context_information(
        self,
    ) -> None:
        """Verify that scenario and target information is preserved."""
        agent = DiscoveryAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert result.output["agent_id"] == "discovery"
        assert result.output["scenario_id"] == "discovery-test-scenario"
        assert result.output["target"] == "authorized-lab"

    def test_unique_assets_are_discovered(self) -> None:
        """Verify that unique assets are extracted."""
        agent = DiscoveryAgent()

        observations: list[dict[str, Any]] = [
            {"asset": "server-01"},
            {"asset": "server-02"},
            {"asset": "server-03"},
        ]

        result = agent.execute(create_context(observations))

        assets = result.output["assets"]

        assert result.output["asset_count"] == 3
        assert len(assets) == 3
        assert [asset["asset"] for asset in assets] == [
            "server-01",
            "server-02",
            "server-03",
        ]

    def test_duplicate_assets_are_grouped(
        self,
    ) -> None:
        """Verify that observations for duplicate assets are grouped."""
        agent = DiscoveryAgent()

        observations: list[dict[str, Any]] = [
            {"asset": "server-01", "service": "https"},
            {"asset": "server-01", "service": "ssh"},
            {"asset": "server-02", "service": "dns"},
        ]

        result = agent.execute(create_context(observations))

        assets = result.output["assets"]

        assert result.output["asset_count"] == 2
        assert assets[0] == {
            "asset": "server-01",
            "observation_indexes": [0, 1],
            "observation_count": 2,
        }
        assert assets[1] == {
            "asset": "server-02",
            "observation_indexes": [2],
            "observation_count": 1,
        }

    def test_asset_names_are_normalized(self) -> None:
        """Verify that surrounding asset-name whitespace is removed."""
        agent = DiscoveryAgent()

        observations: list[dict[str, Any]] = [
            {"asset": " server-01 "},
            {"asset": "server-01"},
        ]

        result = agent.execute(create_context(observations))

        assets = result.output["assets"]

        assert result.output["asset_count"] == 1
        assert assets[0]["asset"] == "server-01"
        assert assets[0]["observation_indexes"] == [0, 1]
        assert assets[0]["observation_count"] == 2

    def test_empty_observations_are_supported(
        self,
    ) -> None:
        """Verify that an empty observation list is accepted."""
        agent = DiscoveryAgent()

        result = agent.execute(create_context([]))

        assert result.output["assets"] == []
        assert result.output["asset_count"] == 0
        assert result.output["observation_count"] == 0
        assert result.state == AgentState.COMPLETED

    def test_tuple_observations_are_supported(
        self,
    ) -> None:
        """Verify that tuple observations are accepted."""
        agent = DiscoveryAgent()

        observations: tuple[dict[str, Any], ...] = (
            {"asset": "server-01"},
            {"asset": "server-02"},
        )

        result = agent.execute(create_context(observations))

        assert result.output["asset_count"] == 2
        assert result.output["observation_count"] == 2

    @pytest.mark.parametrize(
        "observations",
        INVALID_COLLECTIONS,
    )
    def test_invalid_observation_collection_is_rejected(
        self,
        observations: Any,
    ) -> None:
        """Verify that invalid observation collections are rejected."""
        agent = DiscoveryAgent()

        with pytest.raises(
            ValueError,
            match="Discovery requires an observations list or tuple",
        ):
            agent.execute(create_context(observations))

        assert agent.state == AgentState.FAILED

    @pytest.mark.parametrize(
        "observation",
        INVALID_OBSERVATIONS,
    )
    def test_non_mapping_observation_is_rejected(
        self,
        observation: Any,
    ) -> None:
        """Verify that non-mapping observations are rejected."""
        agent = DiscoveryAgent()

        with pytest.raises(
            ValueError,
            match="must be a mapping",
        ):
            agent.execute(create_context([observation]))

        assert agent.state == AgentState.FAILED

    @pytest.mark.parametrize(
        "observation",
        INVALID_ASSETS,
    )
    def test_invalid_asset_field_is_rejected(
        self,
        observation: dict[str, Any],
    ) -> None:
        """Verify that missing or invalid asset fields are rejected."""
        agent = DiscoveryAgent()

        with pytest.raises(
            ValueError,
            match="must contain a non-empty string asset field",
        ):
            agent.execute(create_context([observation]))

        assert agent.state == AgentState.FAILED

    def test_error_message_contains_observation_index(
        self,
    ) -> None:
        """Verify that validation errors identify the invalid observation."""
        agent = DiscoveryAgent()

        observations: list[dict[str, Any]] = [
            {"asset": "server-01"},
            {"asset": ""},
        ]

        with pytest.raises(
            ValueError,
            match="Observation at index 1",
        ):
            agent.execute(create_context(observations))

        assert agent.state == AgentState.FAILED

    def test_mismatched_agent_id_is_rejected(
        self,
    ) -> None:
        """Verify that mismatched agent identifiers are rejected."""
        agent = DiscoveryAgent()

        with pytest.raises(ValueError):
            agent.execute(
                create_context(
                    observations=[],
                    agent_id="recon",
                )
            )

        assert agent.state == AgentState.IDLE


class TestDiscoveryAgentDeterminism:
    """Test deterministic discovery behavior."""

    def test_identical_inputs_produce_identical_outputs(
        self,
    ) -> None:
        """Verify that identical inputs produce identical outputs."""
        observations: list[dict[str, Any]] = [
            {"asset": "server-01"},
            {"asset": "server-02"},
            {"asset": "server-01"},
        ]

        first_agent = DiscoveryAgent()
        second_agent = DiscoveryAgent()

        first_result = first_agent.execute(create_context(observations))

        second_result = second_agent.execute(create_context(observations))

        assert first_result.output == second_result.output

    def test_first_seen_asset_order_is_preserved(
        self,
    ) -> None:
        """Verify that assets retain their first-seen order."""
        agent = DiscoveryAgent()

        observations: list[dict[str, Any]] = [
            {"asset": "server-03"},
            {"asset": "server-01"},
            {"asset": "server-02"},
            {"asset": "server-03"},
        ]

        result = agent.execute(create_context(observations))

        assets = result.output["assets"]

        assert [asset["asset"] for asset in assets] == [
            "server-03",
            "server-01",
            "server-02",
        ]

        assert assets[0]["observation_indexes"] == [0, 3]


class TestDiscoveryAgentSecurityBoundaries:
    """Test discovery agent security boundaries."""

    def test_network_activity_is_disabled(
        self,
    ) -> None:
        """Verify that discovery does not perform network activity."""
        agent = DiscoveryAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert result.output["network_activity"] is False

    def test_execution_mode_is_supplied_data_only(
        self,
    ) -> None:
        """Verify that discovery only processes supplied data."""
        agent = DiscoveryAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert result.output["execution_mode"] == "supplied_data_only"

    def test_result_is_not_a_verified_finding(
        self,
    ) -> None:
        """Verify that discovered assets are not verified findings."""
        agent = DiscoveryAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert result.output["result_kind"] == "simulation_observation"
        assert result.output["verification_status"] == "not_verified"
