"""Supported risk categories for AAPP-MART."""

from enum import StrEnum


class RiskCategory(StrEnum):
    """Supported categories for security risk classification."""

    NETWORK_SECURITY = "network_security"
    APPLICATION_SECURITY = "application_security"
    IDENTITY_AND_ACCESS = "identity_and_access"
    CONFIGURATION = "configuration"
    DATA_SECURITY = "data_security"
    ENDPOINT_SECURITY = "endpoint_security"
    CLOUD_SECURITY = "cloud_security"
    SUPPLY_CHAIN = "supply_chain"
    OPERATIONAL_SECURITY = "operational_security"


__all__ = ["RiskCategory"]
