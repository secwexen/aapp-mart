"""Simulation scenario registration and lookup."""

from aapp_mart.simulation.scenario import SimulationScenario


class SimulationScenarioRegistry:
    """Registry for simulation scenario definitions."""

    def __init__(self) -> None:
        self._scenarios: dict[str, SimulationScenario] = {}

    def register(self, scenario: object) -> None:
        """Register a simulation scenario."""
        if not isinstance(scenario, SimulationScenario):
            raise TypeError("Scenario must be a SimulationScenario instance.")

        scenario_id = scenario.scenario_id

        if scenario_id in self._scenarios:
            raise ValueError(f"Scenario already registered: {scenario_id}")

        self._scenarios[scenario_id] = scenario

    def get(self, scenario_id: str) -> SimulationScenario:
        """Return a registered scenario by its identifier."""
        try:
            return self._scenarios[scenario_id]
        except KeyError as exc:
            raise KeyError(f"Scenario not found: {scenario_id}") from exc

    def contains(self, scenario_id: str) -> bool:
        """Check whether a scenario is registered."""
        return scenario_id in self._scenarios

    def list_scenarios(self) -> tuple[SimulationScenario, ...]:
        """Return registered scenarios in registration order."""
        return tuple(self._scenarios.values())
