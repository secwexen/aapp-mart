"""Risk severity classification based on deterministic risk scores."""

from aapp_mart.shared.constants import MAX_RISK_SCORE, Severity
from aapp_mart.shared.validators import require_bounded_number


def classify_risk_severity(score: object) -> Severity:
    """Map a validated risk score to a standardized severity level."""
    validated_score = require_bounded_number(
        score,
        "Risk score",
        0.0,
        MAX_RISK_SCORE,
    )

    if validated_score == 0.0:
        return Severity.INFO

    if validated_score < 4.0:
        return Severity.LOW

    if validated_score < 7.0:
        return Severity.MEDIUM

    if validated_score < 9.0:
        return Severity.HIGH

    return Severity.CRITICAL


__all__ = ["classify_risk_severity"]
