"""Privilege escalation simulation agent for MART."""

from collections.abc import Mapping
from typing import Any, TypeGuard, cast

from aapp_mart.agents.base import BaseAgent
from aapp_mart.mart.behavior import AgentContext


def _is_mapping_sequence(
    value: Any,
) -> TypeGuard[list[Any] | tuple[Any, ...]]:
    """Check whether a value is a list or tuple."""
    return isinstance(value, (list, tuple))


class PrivilegeEscalationAgent(BaseAgent):
    """Model privilege escalation scenarios from supplied data.

    This agent performs offline scenario modeling only.
    It does not exploit vulnerabilities, execute commands,
    modify permissions, or access remote systems.
    """

    def __init__(
        self,
        agent_id: str = "privilege_escalation",
    ) -> None:
        """Initialize the privilege escalation agent."""
        super().__init__(agent_id=agent_id)

    def _execute(
        self,
        context: AgentContext,
    ) -> Mapping[str, Any]:
        """Normalize supplied privilege transition scenarios."""
        transitions = context.parameters.get("transitions")

        if not _is_mapping_sequence(transitions):
            raise ValueError("Privilege escalation requires a transitions list or tuple.")

        modeled_transitions: list[dict[str, str]] = []
        invalid_transitions: list[dict[str, Any]] = []

        for index, transition in enumerate(transitions):
            if not isinstance(transition, Mapping):
                invalid_transitions.append(
                    {
                        "index": index,
                        "reason": "Transition must be a mapping.",
                    }
                )
                continue

            typed_transition = cast(
                Mapping[str, Any],
                transition,
            )

            source_privilege = typed_transition.get("source_privilege")
            target_privilege = typed_transition.get("target_privilege")

            if (
                not isinstance(source_privilege, str)
                or not source_privilege.strip()
                or not isinstance(target_privilege, str)
                or not target_privilege.strip()
            ):
                invalid_transitions.append(
                    {
                        "index": index,
                        "reason": ("Transition requires non-empty source_privilege " "and target_privilege."),
                    }
                )
                continue

            modeled_transitions.append(
                {
                    "source_privilege": source_privilege.strip(),
                    "target_privilege": target_privilege.strip(),
                }
            )

        return {
            "agent_id": self.agent_id,
            "scenario_id": context.scenario_id,
            "target": context.target,
            "modeled_transitions": modeled_transitions,
            "transition_count": len(modeled_transitions),
            "invalid_transition_count": len(invalid_transitions),
            "invalid_transitions": invalid_transitions,
            "simulation_mode": "offline_privilege_modeling",
            "system_modification": False,
            "command_execution": False,
            "credential_usage": False,
            "result_kind": "simulation_privilege_transition",
            "verification_status": "not_verified",
        }


__all__ = ["PrivilegeEscalationAgent"]
