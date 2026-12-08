"""Input validation agent for MART simulation."""

from collections.abc import Mapping
from typing import Any, TypeGuard, cast

from aapp_mart.agents.base import BaseAgent
from aapp_mart.mart.behavior import AgentContext


def _is_observation_sequence(
    value: Any,
) -> TypeGuard[list[Any] | tuple[Any, ...]]:
    """Check whether a value is a list or tuple of observations."""
    return isinstance(value, (list, tuple))


class ValidationAgent(BaseAgent):
    """Validate the structure of supplied asset observations.

    This agent performs input and data consistency checks only.
    It does not test vulnerabilities, exploit systems, or verify
    real-world security exposure.
    """

    def __init__(self, agent_id: str = "validation") -> None:
        """Initialize the validation agent."""
        super().__init__(agent_id=agent_id)

    def _execute(
        self,
        context: AgentContext,
    ) -> Mapping[str, Any]:
        """Validate supplied observations and report structural issues."""
        observations = context.parameters.get("observations")

        if not _is_observation_sequence(observations):
            raise ValueError("Validation requires an observations list or tuple.")

        validated_count = 0
        invalid_observations: list[dict[str, Any]] = []

        for index, observation in enumerate(observations):
            if not isinstance(observation, Mapping):
                invalid_observations.append(
                    {
                        "index": index,
                        "reason": "Observation must be a mapping.",
                    }
                )
                continue

            typed_observation = cast(
                Mapping[str, Any],
                observation,
            )

            asset = typed_observation.get("asset")

            if not isinstance(asset, str) or not asset.strip():
                invalid_observations.append(
                    {
                        "index": index,
                        "reason": "Missing or invalid asset identifier.",
                    }
                )
                continue

            validated_count += 1

        return {
            "agent_id": self.agent_id,
            "scenario_id": context.scenario_id,
            "target": context.target,
            "validated_count": validated_count,
            "invalid_count": len(invalid_observations),
            "invalid_observations": invalid_observations,
            "input_valid": not invalid_observations,
            "validation_scope": "input_structure_only",
            "result_kind": "simulation_validation",
            "verification_status": "not_verified",
            "network_activity": False,
        }


__all__ = ["ValidationAgent"]
