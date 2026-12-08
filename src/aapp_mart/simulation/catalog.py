"""Default Community Edition simulation scenario catalog."""

from aapp_mart.simulation.registry import SimulationScenarioRegistry
from aapp_mart.simulation.scenario import SimulationScenario
from aapp_mart.simulation.step import SimulationStep


def build_default_scenario_registry() -> SimulationScenarioRegistry:
    """Build the default offline MART scenario registry."""
    registry = SimulationScenarioRegistry()

    scenarios = (
        SimulationScenario(
            scenario_id="offline_reconnaissance",
            name="Offline Reconnaissance",
            description=(
                "Processes explicitly supplied reconnaissance observations. "
                "Does not perform network discovery or scanning."
            ),
            steps=(
                SimulationStep(
                    step_id="reconnaissance-001",
                    name="Process Supplied Observations",
                    action="recon",
                ),
            ),
        ),
        SimulationScenario(
            scenario_id="offline_asset_discovery",
            name="Offline Asset Discovery",
            description=(
                "Extracts asset identifiers from supplied observations " "without accessing external systems."
            ),
            steps=(
                SimulationStep(
                    step_id="asset-discovery-001",
                    name="Extract Supplied Assets",
                    action="discovery",
                ),
            ),
        ),
        SimulationScenario(
            scenario_id="offline_input_validation",
            name="Offline Input Validation",
            description=("Checks the structure of supplied asset observations. " "Does not verify security exposure."),
            steps=(
                SimulationStep(
                    step_id="input-validation-001",
                    name="Validate Observation Structure",
                    action="validation",
                ),
            ),
        ),
        SimulationScenario(
            scenario_id="offline_privilege_transition_analysis",
            name="Offline Privilege Transition Analysis",
            description=(
                "Models supplied privilege transitions without exploiting "
                "vulnerabilities or modifying system permissions."
            ),
            steps=(
                SimulationStep(
                    step_id="privilege-analysis-001",
                    name="Model Privilege Transitions",
                    action="privilege_escalation",
                ),
            ),
        ),
        SimulationScenario(
            scenario_id="offline_lateral_path_analysis",
            name="Offline Lateral Path Analysis",
            description=(
                "Models movement paths from supplied relationships without " "network connections or credential usage."
            ),
            steps=(
                SimulationStep(
                    step_id="lateral-path-001",
                    name="Model Supplied Relationships",
                    action="lateral_movement",
                ),
            ),
        ),
    )

    for scenario in scenarios:
        registry.register(scenario)

    return registry


__all__ = ["build_default_scenario_registry"]
