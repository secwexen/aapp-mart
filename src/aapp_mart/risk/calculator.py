"""Risk assessment orchestration and result generation."""

from __future__ import annotations

from typing import Any

from aapp_mart.risk.classification import RiskClassification
from aapp_mart.risk.factors import RiskScoringFactors
from aapp_mart.risk.models import Risk, RiskAssessment, RiskAssessmentResult, RiskAssessmentStatus, RiskScore
from aapp_mart.risk.scorer import calculate_risk_score


def _validate_inputs(
    risk: object,
    assessment: object,
    classification: object,
    factors: object,
) -> tuple[
    Risk,
    RiskAssessment,
    RiskClassification,
    RiskScoringFactors,
]:
    """Validate calculator inputs and their relationships."""
    if not isinstance(risk, Risk):
        raise TypeError("risk must be a Risk instance.")

    if not isinstance(assessment, RiskAssessment):
        raise TypeError("assessment must be a RiskAssessment instance.")

    if not isinstance(classification, RiskClassification):
        raise TypeError("classification must be a RiskClassification instance.")

    if not isinstance(factors, RiskScoringFactors):
        raise TypeError("factors must be a RiskScoringFactors instance.")

    if risk.risk_id != assessment.risk_id:
        raise ValueError("Risk ID must match the assessment risk ID.")

    if risk.risk_id != classification.risk_id:
        raise ValueError("Risk ID must match the classification risk ID.")

    if assessment.status not in {
        RiskAssessmentStatus.PENDING,
        RiskAssessmentStatus.RUNNING,
    }:
        raise ValueError("Only pending or running assessments can be calculated.")

    return risk, assessment, classification, factors


def _validate_summary(
    summary: object,
    risk: Risk,
) -> str:
    """Validate or generate an assessment summary."""
    if summary is None:
        return f"Risk assessment completed for '{risk.title}'."

    if not isinstance(summary, str):
        raise TypeError("Summary must be a string or None.")

    normalized = summary.strip()

    if not normalized:
        raise ValueError("Summary must not be empty.")

    return normalized


def _build_metadata(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
) -> dict[str, Any]:
    """Build structured metadata for the assessment result."""
    return {
        "risk": risk.to_dict(),
        "assessment": assessment.to_dict(),
        "classification": classification.to_dict(),
    }


def calculate_risk_assessment(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
    factors: RiskScoringFactors,
    summary: str | None = None,
) -> RiskAssessmentResult:
    """Calculate a risk score and produce a structured assessment result."""
    risk, assessment, classification, factors = _validate_inputs(
        risk,
        assessment,
        classification,
        factors,
    )

    normalized_summary = _validate_summary(summary, risk)

    score_value = calculate_risk_score(factors)

    risk_score = RiskScore(
        likelihood=factors.likelihood,
        impact=factors.impact,
        score=score_value,
    )

    return RiskAssessmentResult(
        risk_id=risk.risk_id,
        assessment_id=assessment.assessment_id,
        summary=normalized_summary,
        status=RiskAssessmentStatus.COMPLETED,
        metadata=_build_metadata(
            risk,
            assessment,
            classification,
        ),
        risk_score=risk_score,
    )


__all__ = ["calculate_risk_assessment"]
