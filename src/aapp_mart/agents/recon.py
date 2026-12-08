"""Reconnaissance agent for MART simulation."""

from collections.abc import Mapping
from typing import Any, TypeGuard, cast

from aapp_mart.agents.base import BaseAgent
from aapp_mart.mart.behavior import AgentContext


def _is_observation_sequence(
    value: Any,
) -> TypeGuard[list[Any] | tuple[Any, ...]]:
    """Check whether a value is a list or tuple of observations."""
    return isinstance(value, (list, tuple))


class ReconAgent(BaseAgent):
    """Process explicitly supplied reconnaissance observations.

    This implementation performs passive, input-driven processing only.
    It does not scan networks, connect to targets, or verify security
    vulnerabilities.
    """

    def __init__(self, agent_id: str = "recon") -> None:
        """Initialize the reconnaissance agent."""
        super().__init__(agent_id=agent_id)

    def _execute(
        self,
        context: AgentContext,
    ) -> Mapping[str, Any]:
        """Normalize and report supplied reconnaissance observations."""
        observations = context.parameters.get("observations")

        if not _is_observation_sequence(observations):
            raise ValueError("Reconnaissance requires an observations list or tuple.")

        normalized_observations: list[dict[str, Any]] = []

        for index, observation in enumerate(observations):
            if not isinstance(observation, Mapping):
                raise ValueError(f"Observation at index {index} must be a mapping.")

            typed_observation = cast(
                Mapping[str, Any],
                observation,
            )

            if not typed_observation:
                raise ValueError(f"Observation at index {index} must not be empty.")

            normalized_observation: dict[str, Any] = dict(typed_observation)
            normalized_observations.append(normalized_observation)

        return {
            "agent_id": self.agent_id,
            "scenario_id": context.scenario_id,
            "target": context.target,
            "observations": normalized_observations,
            "observation_count": len(normalized_observations),
            "execution_mode": "supplied_data_only",
            "network_activity": False,
            "result_kind": "simulation_observation",
            "verification_status": "not_verified",
        }


__all__ = ["ReconAgent"]
