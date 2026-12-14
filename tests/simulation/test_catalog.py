"""Tests for the default simulation scenario catalog."""

from aapp_mart.simulation.catalog import build_default_scenario_registry


def test_default_registry_contains_all_scenarios() -> None:
    """Verify that all default scenarios are registered."""
    registry = build_default_scenario_registry()

    expected_ids = (
        "offline_reconnaissance",
        "offline_asset_discovery",
        "offline_input_validation",
        "offline_privilege_transition_analysis",
        "offline_lateral_path_analysis",
    )

    scenarios = registry.list_scenarios()

    assert len(scenarios) == 5
    assert tuple(scenario.scenario_id for scenario in scenarios) == expected_ids


def test_default_registry_contains_expected_scenario_names() -> None:
    """Verify the names of all default scenarios."""
    registry = build_default_scenario_registry()

    expected_names = {
        "offline_reconnaissance": "Offline Reconnaissance",
        "offline_asset_discovery": "Offline Asset Discovery",
        "offline_input_validation": "Offline Input Validation",
        "offline_privilege_transition_analysis": ("Offline Privilege Transition Analysis"),
        "offline_lateral_path_analysis": ("Offline Lateral Path Analysis"),
    }

    for scenario_id, expected_name in expected_names.items():
        scenario = registry.get(scenario_id)
        assert scenario.name == expected_name


def test_default_scenarios_have_expected_actions() -> None:
    """Verify that each scenario references its expected agent action."""
    registry = build_default_scenario_registry()

    expected_actions = {
        "offline_reconnaissance": "recon",
        "offline_asset_discovery": "discovery",
        "offline_input_validation": "validation",
        "offline_privilege_transition_analysis": ("privilege_escalation"),
        "offline_lateral_path_analysis": "lateral_movement",
    }

    for scenario_id, expected_action in expected_actions.items():
        scenario = registry.get(scenario_id)

        assert len(scenario.steps) == 1
        assert scenario.steps[0].action == expected_action


def test_default_scenarios_describe_offline_boundaries() -> None:
    """Verify that scenario descriptions document offline limitations."""
    registry = build_default_scenario_registry()

    expected_descriptions = {
        "offline_reconnaissance": ("Does not perform network discovery or scanning."),
        "offline_asset_discovery": ("without accessing external systems."),
        "offline_input_validation": ("Does not verify security exposure."),
        "offline_privilege_transition_analysis": (
            "without exploiting vulnerabilities or modifying system " "permissions."
        ),
        "offline_lateral_path_analysis": ("without network connections or credential usage."),
    }

    for scenario_id, expected_text in expected_descriptions.items():
        scenario = registry.get(scenario_id)
        assert expected_text in scenario.description


def test_default_registry_creates_independent_instances() -> None:
    """Verify that each call creates an independent registry."""
    first_registry = build_default_scenario_registry()
    second_registry = build_default_scenario_registry()

    assert first_registry is not second_registry
    assert first_registry.list_scenarios() == second_registry.list_scenarios()
