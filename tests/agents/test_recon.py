"""Tests for the MART reconnaissance agent."""

from typing import Any

import pytest

from aapp_mart.agents.recon import ReconAgent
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
    agent_id: str = "recon",
) -> AgentContext:
    """Create a reconnaissance agent context."""
    return AgentContext(
        agent_id=agent_id,
        scenario_id="recon-test-scenario",
        target="authorized-lab",
        parameters={
            "observations": observations,
        },
    )


class TestReconAgentInitialization:
    """Test reconnaissance agent initialization."""

    def test_default_agent_id(self) -> None:
        """Verify the default reconnaissance agent ID."""
        agent = ReconAgent()

        assert agent.agent_id == "recon"

    def test_custom_agent_id(self) -> None:
        """Verify that a custom agent ID is preserved."""
        agent = ReconAgent(agent_id="custom-recon")

        assert agent.agent_id == "custom-recon"

    def test_initial_state_is_idle(self) -> None:
        """Verify that the initial state is IDLE."""
        agent = ReconAgent()

        assert agent.state == AgentState.IDLE


class TestReconAgentExecution:
    """Test reconnaissance agent execution."""

    def test_successful_execution_returns_behavior_result(
        self,
    ) -> None:
        """Verify successful execution returns a behavior result."""
        agent = ReconAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {
                        "asset": "server-01",
                        "service": "https",
                        "port": 443,
                    }
                ]
            )
        )

        assert isinstance(result, AgentBehaviorResult)
        assert result.agent_id == "recon"
        assert result.state == AgentState.COMPLETED

    def test_execution_preserves_observations(self) -> None:
        """Verify that supplied observations are preserved."""
        agent = ReconAgent()

        observations: list[dict[str, Any]] = [
            {
                "asset": "server-01",
                "service": "https",
                "port": 443,
            },
            {
                "asset": "server-02",
                "service": "ssh",
                "port": 22,
            },
        ]

        result = agent.execute(create_context(observations))

        assert result.output["observations"] == observations
        assert result.output["observation_count"] == 2

    def test_execution_preserves_scenario_and_target(
        self,
    ) -> None:
        """Verify that scenario and target information is preserved."""
        agent = ReconAgent()

        result = agent.execute(create_context(observations=[]))

        assert result.output["scenario_id"] == "recon-test-scenario"
        assert result.output["target"] == "authorized-lab"

    def test_empty_observations_are_supported(self) -> None:
        """Verify that an empty observation collection is accepted."""
        agent = ReconAgent()

        result = agent.execute(create_context([]))

        assert result.output["observations"] == []
        assert result.output["observation_count"] == 0
        assert result.state == AgentState.COMPLETED

    @pytest.mark.parametrize(
        "observations",
        INVALID_COLLECTIONS,
    )
    def test_invalid_observation_collection_is_rejected(
        self,
        observations: Any,
    ) -> None:
        """Verify that invalid observation collections are rejected."""
        agent = ReconAgent()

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
    def test_non_mapping_observation_is_rejected(
        self,
        observation: Any,
    ) -> None:
        """Verify that non-mapping observations are rejected."""
        agent = ReconAgent()

        with pytest.raises(
            ValueError,
            match="must be a mapping",
        ):
            agent.execute(create_context([observation]))

        assert agent.state == AgentState.FAILED

    def test_empty_observation_is_rejected(self) -> None:
        """Verify that empty observation mappings are rejected."""
        agent = ReconAgent()

        with pytest.raises(
            ValueError,
            match="must not be empty",
        ):
            agent.execute(create_context([{}]))

        assert agent.state == AgentState.FAILED

    def test_execution_rejects_mismatched_agent_id(
        self,
    ) -> None:
        """Verify that mismatched agent identifiers are rejected."""
        agent = ReconAgent()

        with pytest.raises(ValueError):
            agent.execute(
                create_context(
                    observations=[],
                    agent_id="discovery",
                )
            )

        assert agent.state == AgentState.IDLE


class TestReconAgentDeterminism:
    """Test deterministic reconnaissance behavior."""

    def test_identical_inputs_produce_identical_outputs(
        self,
    ) -> None:
        """Verify identical inputs produce identical outputs."""
        observations: list[dict[str, Any]] = [
            {
                "asset": "server-01",
                "service": "https",
                "port": 443,
            }
        ]

        first_agent = ReconAgent()
        second_agent = ReconAgent()

        first_result = first_agent.execute(create_context(observations))

        second_result = second_agent.execute(create_context(observations))

        assert first_result.output == second_result.output

    def test_observation_order_is_preserved(self) -> None:
        """Verify that the original observation order is preserved."""
        agent = ReconAgent()

        observations: list[dict[str, Any]] = [
            {"asset": "server-03"},
            {"asset": "server-01"},
            {"asset": "server-02"},
        ]

        result = agent.execute(create_context(observations))

        assert result.output["observations"] == observations


class TestReconAgentSecurityBoundaries:
    """Test reconnaissance agent security boundaries."""

    def test_network_activity_is_disabled(self) -> None:
        """Verify that reconnaissance does not perform network activity."""
        agent = ReconAgent()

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
        """Verify that execution is restricted to supplied data."""
        agent = ReconAgent()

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
        """Verify that simulation observations are not verified findings."""
        agent = ReconAgent()

        result = agent.execute(
            create_context(
                observations=[
                    {"asset": "server-01"},
                ]
            )
        )

        assert result.output["result_kind"] == "simulation_observation"
        assert result.output["verification_status"] == "not_verified"
