"""Deterministic risk scoring implementation."""

from aapp_mart.risk.factors import RiskScoringFactors
from aapp_mart.shared.constants import MAX_RISK_SCORE


def calculate_risk_score(factors: object) -> float:
    """Calculate a deterministic risk score from validated factors."""
    if not isinstance(factors, RiskScoringFactors):
        raise TypeError("factors must be a RiskScoringFactors instance.")

    score = factors.likelihood * factors.impact

    if not 0.0 <= score <= MAX_RISK_SCORE:
        raise ValueError(f"Risk score must be between 0.0 and {MAX_RISK_SCORE}.")

    return score


__all__ = ["calculate_risk_score"]
