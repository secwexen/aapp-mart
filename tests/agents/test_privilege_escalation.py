"""Tests for the MART privilege escalation simulation agent."""

from typing import Any

import pytest

from aapp_mart.agents.privilege_escalation import PrivilegeEscalationAgent
from aapp_mart.mart.behavior import AgentBehaviorResult, AgentContext
from aapp_mart.mart.state import AgentState

INVALID_COLLECTIONS: tuple[Any, ...] = (
    None,
    "invalid",
    123,
    {},
    set[Any](),
)

INVALID_TRANSITIONS: tuple[Any, ...] = (
    None,
    "invalid",
    123,
    [],
    (),
)

INVALID_PRIVILEGES: tuple[dict[str, Any], ...] = (
    {},
    {"source_privilege": "user"},
    {"target_privilege": "admin"},
    {"source_privilege": None, "target_privilege": "admin"},
    {"source_privilege": "user", "target_privilege": None},
    {"source_privilege": 123, "target_privilege": "admin"},
    {"source_privilege": "user", "target_privilege": 456},
    {"source_privilege": "", "target_privilege": "admin"},
    {"source_privilege": "user", "target_privilege": ""},
    {"source_privilege": " ", "target_privilege": "admin"},
    {"source_privilege": "user", "target_privilege": " "},
)


def create_context(
    transitions: Any,
    agent_id: str = "privilege_escalation",
) -> AgentContext:
    """Create a privilege escalation agent context."""
    return AgentContext(
        agent_id=agent_id,
        scenario_id="privilege-escalation-test-scenario",
        target="authorized-lab",
        parameters={"transitions": transitions},
    )


class TestPrivilegeEscalationAgentInitialization:
    """Test privilege escalation agent initialization."""

    def test_default_agent_id(self) -> None:
        """Verify the default agent identifier."""
        agent = PrivilegeEscalationAgent()

        assert agent.agent_id == "privilege_escalation"

    def test_custom_agent_id(self) -> None:
        """Verify that a custom agent identifier is preserved."""
        agent = PrivilegeEscalationAgent(
            agent_id="custom-privilege-escalation",
        )

        assert agent.agent_id == "custom-privilege-escalation"

    def test_initial_state_is_idle(self) -> None:
        """Verify that the initial state is IDLE."""
        agent = PrivilegeEscalationAgent()

        assert agent.state == AgentState.IDLE


class TestPrivilegeEscalationAgentExecution:
    """Test privilege escalation agent execution."""

    def test_successful_execution_returns_behavior_result(self) -> None:
        """Verify successful execution returns an agent behavior result."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source_privilege": "user",
                        "target_privilege": "admin",
                    }
                ]
            )
        )

        assert isinstance(result, AgentBehaviorResult)
        assert result.agent_id == "privilege_escalation"
        assert result.state == AgentState.COMPLETED
        assert agent.state == AgentState.COMPLETED

    def test_valid_transitions_are_modeled(self) -> None:
        """Verify valid privilege transitions are normalized."""
        agent = PrivilegeEscalationAgent()

        transitions = [
            {
                "source_privilege": "user",
                "target_privilege": "admin",
            },
            {
                "source_privilege": "admin",
                "target_privilege": "system",
            },
        ]

        result = agent.execute(create_context(transitions))

        assert result.output["modeled_transitions"] == [
            {
                "source_privilege": "user",
                "target_privilege": "admin",
            },
            {
                "source_privilege": "admin",
                "target_privilege": "system",
            },
        ]
        assert result.output["transition_count"] == 2
        assert result.output["invalid_transition_count"] == 0
        assert result.output["invalid_transitions"] == []

    def test_privilege_whitespace_is_normalized(self) -> None:
        """Verify privilege identifiers are stripped of whitespace."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source_privilege": "  user  ",
                        "target_privilege": "  admin  ",
                    }
                ]
            )
        )

        assert result.output["modeled_transitions"] == [
            {
                "source_privilege": "user",
                "target_privilege": "admin",
            }
        ]

    def test_empty_transition_list_is_supported(self) -> None:
        """Verify an empty transition list produces no modeled transitions."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(create_context([]))

        assert result.output["modeled_transitions"] == []
        assert result.output["transition_count"] == 0
        assert result.output["invalid_transition_count"] == 0
        assert result.output["invalid_transitions"] == []

    def test_transition_tuple_is_supported(self) -> None:
        """Verify tuple input is accepted."""
        agent = PrivilegeEscalationAgent()

        transitions = (
            {
                "source_privilege": "user",
                "target_privilege": "admin",
            },
        )

        result = agent.execute(create_context(transitions))

        assert result.output["transition_count"] == 1

    def test_execution_preserves_context_information(self) -> None:
        """Verify scenario and target information is preserved."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source_privilege": "user",
                        "target_privilege": "admin",
                    }
                ]
            )
        )

        assert result.output["scenario_id"] == ("privilege-escalation-test-scenario")
        assert result.output["target"] == "authorized-lab"

    def test_custom_agent_id_is_preserved_in_output(self) -> None:
        """Verify the configured agent identifier appears in output."""
        agent = PrivilegeEscalationAgent(agent_id="custom-agent")

        result = agent.execute(
            create_context(
                [
                    {
                        "source_privilege": "user",
                        "target_privilege": "admin",
                    }
                ],
                agent_id="custom-agent",
            )
        )

        assert result.output["agent_id"] == "custom-agent"

    def test_mismatched_agent_id_is_rejected(self) -> None:
        """Verify a mismatched context agent identifier is rejected."""
        agent = PrivilegeEscalationAgent()

        with pytest.raises(ValueError):
            agent.execute(
                create_context(
                    [],
                    agent_id="discovery",
                )
            )

        assert agent.state == AgentState.IDLE


class TestPrivilegeEscalationAgentValidation:
    """Test privilege transition validation behavior."""

    @pytest.mark.parametrize(
        "transitions",
        INVALID_COLLECTIONS,
    )
    def test_invalid_transition_collection_is_rejected(
        self,
        transitions: Any,
    ) -> None:
        """Verify invalid transition collections raise ValueError."""
        agent = PrivilegeEscalationAgent()

        with pytest.raises(ValueError, match="transitions list or tuple"):
            agent.execute(create_context(transitions))

        assert agent.state == AgentState.FAILED

    @pytest.mark.parametrize(
        "transition",
        INVALID_TRANSITIONS,
    )
    def test_non_mapping_transition_is_reported(
        self,
        transition: Any,
    ) -> None:
        """Verify non-mapping transition records are reported."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(create_context([transition]))

        assert result.output["transition_count"] == 0
        assert result.output["invalid_transition_count"] == 1
        assert result.output["invalid_transitions"] == [
            {
                "index": 0,
                "reason": "Transition must be a mapping.",
            }
        ]

    @pytest.mark.parametrize(
        "transition",
        INVALID_PRIVILEGES,
    )
    def test_invalid_privilege_identifiers_are_reported(
        self,
        transition: dict[str, Any],
    ) -> None:
        """Verify missing or invalid privilege identifiers are reported."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(create_context([transition]))

        assert result.output["transition_count"] == 0
        assert result.output["invalid_transition_count"] == 1
        assert result.output["invalid_transitions"][0]["index"] == 0
        assert result.output["invalid_transitions"][0]["reason"] == (
            "Transition requires non-empty source_privilege " "and target_privilege."
        )

    def test_invalid_transition_does_not_discard_valid_transitions(
        self,
    ) -> None:
        """Verify valid transitions are retained alongside invalid records."""
        agent = PrivilegeEscalationAgent()

        transitions: list[Any] = [
            {
                "source_privilege": "user",
                "target_privilege": "admin",
            },
            None,
            {
                "source_privilege": "admin",
                "target_privilege": "system",
            },
        ]

        result = agent.execute(create_context(transitions))

        assert result.output["transition_count"] == 2
        assert result.output["invalid_transition_count"] == 1

    def test_invalid_transition_indexes_are_preserved(self) -> None:
        """Verify invalid transition indexes match input positions."""
        agent = PrivilegeEscalationAgent()

        transitions: list[Any] = [
            {
                "source_privilege": "user",
                "target_privilege": "admin",
            },
            None,
            {},
            {
                "source_privilege": "admin",
                "target_privilege": "system",
            },
        ]

        result = agent.execute(create_context(transitions))

        invalid_transitions = result.output["invalid_transitions"]

        assert [item["index"] for item in invalid_transitions] == [1, 2]


class TestPrivilegeEscalationAgentSecurityBoundaries:
    """Test privilege escalation agent security boundaries."""

    def test_simulation_mode_is_offline(self) -> None:
        """Verify the agent operates in offline modeling mode."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source_privilege": "user",
                        "target_privilege": "admin",
                    }
                ]
            )
        )

        assert result.output["simulation_mode"] == ("offline_privilege_modeling")

    def test_system_modification_is_disabled(self) -> None:
        """Verify that no system permissions or settings are modified."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source_privilege": "user",
                        "target_privilege": "admin",
                    }
                ]
            )
        )

        assert result.output["system_modification"] is False

    def test_command_execution_is_disabled(self) -> None:
        """Verify that no commands are executed."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source_privilege": "user",
                        "target_privilege": "admin",
                    }
                ]
            )
        )

        assert result.output["command_execution"] is False

    def test_credential_usage_is_disabled(self) -> None:
        """Verify that no credentials are used."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source_privilege": "user",
                        "target_privilege": "admin",
                    }
                ]
            )
        )

        assert result.output["credential_usage"] is False

    def test_result_is_not_a_verified_finding(self) -> None:
        """Verify modeled transitions are not marked as verified findings."""
        agent = PrivilegeEscalationAgent()

        result = agent.execute(
            create_context(
                [
                    {
                        "source_privilege": "user",
                        "target_privilege": "admin",
                    }
                ]
            )
        )

        assert result.output["result_kind"] == ("simulation_privilege_transition")
        assert result.output["verification_status"] == "not_verified"
