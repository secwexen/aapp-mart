"""Lateral movement simulation agent for MART."""

from collections.abc import Mapping
from typing import Any, TypeGuard, cast

from aapp_mart.agents.base import BaseAgent
from aapp_mart.mart.behavior import AgentContext


def _is_mapping_sequence(
    value: Any,
) -> TypeGuard[list[Any] | tuple[Any, ...]]:
    """Check whether a value is a list or tuple."""
    return isinstance(value, (list, tuple))


class LateralMovementAgent(BaseAgent):
    """Model lateral movement paths from supplied relationship data.

    This agent performs offline scenario modeling only.
    It does not establish network connections, use credentials,
    execute commands, or access remote systems.
    """

    def __init__(self, agent_id: str = "lateral_movement") -> None:
        """Initialize the lateral movement agent."""
        super().__init__(agent_id=agent_id)

    def _execute(
        self,
        context: AgentContext,
    ) -> Mapping[str, Any]:
        """Build simulated movement paths from supplied relationships."""
        relationships = context.parameters.get("relationships")

        if not _is_mapping_sequence(relationships):
            raise ValueError("Lateral movement requires a relationships list or tuple.")

        paths: list[dict[str, str]] = []
        invalid_relationships: list[dict[str, Any]] = []

        for index, relationship in enumerate(relationships):
            if not isinstance(relationship, Mapping):
                invalid_relationships.append(
                    {
                        "index": index,
                        "reason": "Relationship must be a mapping.",
                    }
                )
                continue

            typed_relationship = cast(
                Mapping[str, Any],
                relationship,
            )

            source = typed_relationship.get("source")
            destination = typed_relationship.get("destination")

            if (
                not isinstance(source, str)
                or not source.strip()
                or not isinstance(destination, str)
                or not destination.strip()
            ):
                invalid_relationships.append(
                    {
                        "index": index,
                        "reason": ("Relationship requires non-empty source " "and destination identifiers."),
                    }
                )
                continue

            paths.append(
                {
                    "source": source.strip(),
                    "destination": destination.strip(),
                }
            )

        return {
            "agent_id": self.agent_id,
            "scenario_id": context.scenario_id,
            "target": context.target,
            "movement_paths": paths,
            "path_count": len(paths),
            "invalid_relationship_count": len(invalid_relationships),
            "invalid_relationships": invalid_relationships,
            "simulation_mode": "offline_relationship_modeling",
            "network_activity": False,
            "credential_usage": False,
            "result_kind": "simulation_path",
            "verification_status": "not_verified",
        }


__all__ = ["LateralMovementAgent"]
