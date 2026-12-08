"""Tests for the public MART agents package API."""

import aapp_mart.agents as agents
from aapp_mart.agents.base import BaseAgent
from aapp_mart.agents.discovery import DiscoveryAgent
from aapp_mart.agents.lateral_movement import LateralMovementAgent
from aapp_mart.agents.privilege_escalation import PrivilegeEscalationAgent
from aapp_mart.agents.recon import ReconAgent
from aapp_mart.agents.validation import ValidationAgent

EXPECTED_EXPORTS: tuple[str, ...] = (
    "BaseAgent",
    "ReconAgent",
    "DiscoveryAgent",
    "ValidationAgent",
    "LateralMovementAgent",
    "PrivilegeEscalationAgent",
)


class TestAgentPackageExports:
    """Test public agent package exports."""

    def test_all_expected_exports_are_declared(self) -> None:
        """Verify all public agent classes are declared in __all__."""
        assert agents.__all__ == list(EXPECTED_EXPORTS)

    def test_all_exports_are_unique(self) -> None:
        """Verify public export names contain no duplicates."""
        assert len(agents.__all__) == len(set(agents.__all__))

    def test_all_exports_exist_on_package(self) -> None:
        """Verify every declared export exists on the package."""
        for export_name in agents.__all__:
            assert hasattr(agents, export_name)

    def test_base_agent_is_exported(self) -> None:
        """Verify BaseAgent is available from the package."""
        assert agents.BaseAgent is BaseAgent

    def test_recon_agent_is_exported(self) -> None:
        """Verify ReconAgent is available from the package."""
        assert agents.ReconAgent is ReconAgent

    def test_discovery_agent_is_exported(self) -> None:
        """Verify DiscoveryAgent is available from the package."""
        assert agents.DiscoveryAgent is DiscoveryAgent

    def test_validation_agent_is_exported(self) -> None:
        """Verify ValidationAgent is available from the package."""
        assert agents.ValidationAgent is ValidationAgent

    def test_lateral_movement_agent_is_exported(self) -> None:
        """Verify LateralMovementAgent is available from the package."""
        assert agents.LateralMovementAgent is LateralMovementAgent

    def test_privilege_escalation_agent_is_exported(self) -> None:
        """Verify PrivilegeEscalationAgent is available from the package."""
        assert agents.PrivilegeEscalationAgent is PrivilegeEscalationAgent

    def test_package_exports_only_expected_names(self) -> None:
        """Verify the public API contains exactly the expected exports."""
        assert set(agents.__all__) == set(EXPECTED_EXPORTS)


class TestAgentPackageClassIdentity:
    """Test public agent class identity and inheritance."""

    def test_all_concrete_agents_inherit_from_base_agent(self) -> None:
        """Verify every concrete agent inherits from BaseAgent."""
        concrete_agents = (
            ReconAgent,
            DiscoveryAgent,
            ValidationAgent,
            LateralMovementAgent,
            PrivilegeEscalationAgent,
        )

        for agent_class in concrete_agents:
            assert issubclass(agent_class, BaseAgent)

    def test_public_agent_classes_are_distinct(self) -> None:
        """Verify concrete agent exports reference distinct classes."""
        concrete_agents = (
            ReconAgent,
            DiscoveryAgent,
            ValidationAgent,
            LateralMovementAgent,
            PrivilegeEscalationAgent,
        )

        assert len(concrete_agents) == len(set(concrete_agents))

    def test_package_exports_reference_original_classes(self) -> None:
        """Verify package exports do not wrap or replace agent classes."""
        assert agents.BaseAgent is BaseAgent
        assert agents.ReconAgent is ReconAgent
        assert agents.DiscoveryAgent is DiscoveryAgent
        assert agents.ValidationAgent is ValidationAgent
        assert agents.LateralMovementAgent is LateralMovementAgent
        assert agents.PrivilegeEscalationAgent is PrivilegeEscalationAgent
