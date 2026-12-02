"""Asset discovery agent for MART simulation."""

from collections.abc import Mapping
from typing import Any, TypeGuard, cast

from aapp_mart.agents.base import BaseAgent
from aapp_mart.mart.behavior import AgentContext


def _is_observation_sequence(
    value: Any,
) -> TypeGuard[list[Any] | tuple[Any, ...]]:
    """Check whether a value is a list or tuple of observations."""
    return isinstance(value, (list, tuple))


class DiscoveryAgent(BaseAgent):
    """Extract and group assets from supplied reconnaissance observations.

    This implementation performs passive, input-driven asset discovery.
    It does not scan networks, connect to targets, or verify vulnerabilities.
    """

    def __init__(self, agent_id: str = "discovery") -> None:
        """Initialize the discovery agent."""
        super().__init__(agent_id=agent_id)

    def _execute(
        self,
        context: AgentContext,
    ) -> Mapping[str, Any]:
        """Extract unique assets and group their observation indexes."""
        observations = context.parameters.get("observations")

        if not _is_observation_sequence(observations):
            raise ValueError("Discovery requires an observations list or tuple.")

        discovered_assets: dict[str, list[int]] = {}

        for index, observation in enumerate(observations):
            if not isinstance(observation, Mapping):
                raise ValueError(f"Observation at index {index} must be a mapping.")

            typed_observation = cast(
                Mapping[str, Any],
                observation,
            )

            asset = typed_observation.get("asset")

            if not isinstance(asset, str) or not asset.strip():
                raise ValueError(f"Observation at index {index} must contain " "a non-empty string asset field.")

            asset_id = asset.strip()

            if asset_id not in discovered_assets:
                discovered_assets[asset_id] = []

            discovered_assets[asset_id].append(index)

        assets: list[dict[str, Any]] = [
            {
                "asset": asset_id,
                "observation_indexes": indexes,
                "observation_count": len(indexes),
            }
            for asset_id, indexes in discovered_assets.items()
        ]

        return {
            "agent_id": self.agent_id,
            "scenario_id": context.scenario_id,
            "target": context.target,
            "assets": assets,
            "asset_count": len(assets),
            "observation_count": len(observations),
            "execution_mode": "supplied_data_only",
            "network_activity": False,
            "result_kind": "simulation_observation",
            "verification_status": "not_verified",
        }


__all__ = ["DiscoveryAgent"]
