"""Tests for the MART BaseAgent implementation."""

from typing import Any, Mapping

import pytest

from aapp_mart.agents.base import BaseAgent
from aapp_mart.mart.behavior import AgentBehaviorResult, AgentContext
from aapp_mart.mart.state import AgentState


class TestAgent(BaseAgent):
    """Concrete agent implementation for testing."""

    __test__ = False

    def __init__(
        self,
        agent_id: str = "test-agent",
        should_fail: bool = False,
    ) -> None:
        """Initialize the test agent."""
        super().__init__(agent_id=agent_id)
        self.should_fail = should_fail

    def _execute(
        self,
        context: AgentContext,
    ) -> Mapping[str, Any]:
        """Execute the test agent operation."""
        if self.should_fail:
            raise RuntimeError("Test execution failure.")

        return {
            "scenario_id": context.scenario_id,
            "target": context.target,
            "status": "completed",
        }


def create_context(
    agent_id: str = "test-agent",
) -> AgentContext:
    """Create a valid agent context."""
    return AgentContext(
        agent_id=agent_id,
        scenario_id="test-scenario",
        target="test-target",
        parameters={},
    )


class TestBaseAgentInitialization:
    """Test BaseAgent initialization."""

    def test_initial_state_is_idle(self) -> None:
        """Verify that the initial agent state is IDLE."""
        agent = TestAgent()

        assert agent.state == AgentState.IDLE

    def test_agent_id_is_preserved(self) -> None:
        """Verify that the configured agent ID is preserved."""
        agent = TestAgent(agent_id="recon")

        assert agent.agent_id == "recon"

    @pytest.mark.parametrize("agent_id", ["", " ", "\t"])
    def test_empty_agent_id_is_rejected(
        self,
        agent_id: str,
    ) -> None:
        """Verify that empty agent identifiers are rejected."""
        with pytest.raises(ValueError):
            TestAgent(agent_id=agent_id)


class TestBaseAgentExecution:
    """Test BaseAgent execution lifecycle."""

    def test_successful_execution_returns_behavior_result(
        self,
    ) -> None:
        """Verify that successful execution returns a behavior result."""
        agent = TestAgent()

        result = agent.execute(create_context())

        assert isinstance(result, AgentBehaviorResult)
        assert result.agent_id == "test-agent"
        assert result.state == AgentState.COMPLETED
        assert result.output["scenario_id"] == "test-scenario"
        assert result.output["target"] == "test-target"

    def test_successful_execution_updates_agent_state(
        self,
    ) -> None:
        """Verify that successful execution updates the agent state."""
        agent = TestAgent()

        agent.execute(create_context())

        assert agent.state == AgentState.COMPLETED

    def test_execution_with_mismatched_agent_id_is_rejected(
        self,
    ) -> None:
        """Verify that mismatched context identifiers are rejected."""
        agent = TestAgent()

        with pytest.raises(ValueError):
            agent.execute(create_context(agent_id="another-agent"))

        assert agent.state == AgentState.IDLE

    def test_execution_failure_propagates_exception(
        self,
    ) -> None:
        """Verify that execution failures propagate to the caller."""
        agent = TestAgent(should_fail=True)

        with pytest.raises(
            RuntimeError,
            match="Test execution failure.",
        ):
            agent.execute(create_context())

    def test_execution_failure_updates_agent_state(
        self,
    ) -> None:
        """Verify that failed execution updates the agent state."""
        agent = TestAgent(should_fail=True)

        with pytest.raises(RuntimeError):
            agent.execute(create_context())

        assert agent.state == AgentState.FAILED

    def test_agent_can_execute_again_after_failure(
        self,
    ) -> None:
        """Verify that an agent can execute successfully after failure."""
        agent = TestAgent(should_fail=True)

        with pytest.raises(RuntimeError):
            agent.execute(create_context())

        agent.should_fail = False

        result = agent.execute(create_context())

        assert result.state == AgentState.COMPLETED
        assert agent.state == AgentState.COMPLETED


class TestBaseAgentResult:
    """Test BaseAgent result consistency."""

    def test_result_contains_expected_output(
        self,
    ) -> None:
        """Verify that the result contains the expected output."""
        agent = TestAgent()

        result = agent.execute(create_context())

        assert result.output == {
            "scenario_id": "test-scenario",
            "target": "test-target",
            "status": "completed",
        }

    def test_result_agent_id_matches_agent(
        self,
    ) -> None:
        """Verify that the result agent ID matches the agent."""
        agent = TestAgent(agent_id="discovery")

        result = agent.execute(create_context(agent_id="discovery"))

        assert result.agent_id == agent.agent_id
