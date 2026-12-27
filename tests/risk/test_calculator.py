"""Tests for risk assessment orchestration and result generation."""

from dataclasses import FrozenInstanceError
from uuid import uuid4

import pytest

from aapp_mart.risk.calculator import calculate_risk_assessment
from aapp_mart.risk.categories import RiskCategory
from aapp_mart.risk.classification import RiskClassification
from aapp_mart.risk.factors import RiskScoringFactors
from aapp_mart.risk.models import Risk, RiskAssessment, RiskAssessmentResult, RiskAssessmentStatus

# Pytest fixtures intentionally share names with their test parameters.
# pylint: disable=redefined-outer-name


@pytest.fixture
def risk() -> Risk:
    """Create a sample risk."""
    return Risk(
        title="Unprotected network service",
        description="A network service lacks sufficient protection.",
        metadata={"source": "test"},
    )


@pytest.fixture
def assessment(risk: Risk) -> RiskAssessment:
    """Create a pending assessment."""
    return RiskAssessment(
        risk_id=risk.risk_id,
        metadata={"initiator": "test"},
    )


@pytest.fixture
def classification(risk: Risk) -> RiskClassification:
    """Create a sample risk classification."""
    return RiskClassification(
        risk_id=risk.risk_id,
        category=RiskCategory.NETWORK_SECURITY,
        context={"asset": "test-server"},
        metadata={"source": "test"},
    )


@pytest.fixture
def factors() -> RiskScoringFactors:
    """Create sample scoring factors."""
    return RiskScoringFactors(
        likelihood=0.8,
        impact=7.5,
    )


def test_calculate_risk_assessment_returns_result(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
    factors: RiskScoringFactors,
) -> None:
    """Verify successful assessment result generation."""
    result = calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
    )

    assert isinstance(result, RiskAssessmentResult)
    assert result.risk_id == risk.risk_id
    assert result.assessment_id == assessment.assessment_id
    assert result.status == RiskAssessmentStatus.COMPLETED


def test_calculate_risk_assessment_calculates_score(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
    factors: RiskScoringFactors,
) -> None:
    """Verify deterministic risk score calculation."""
    result = calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
    )

    assert result.risk_score is not None
    assert result.risk_score.likelihood == 0.8
    assert result.risk_score.impact == 7.5
    assert result.risk_score.score == 6.0


def test_calculate_risk_assessment_accepts_running_status(
    risk: Risk,
    classification: RiskClassification,
    factors: RiskScoringFactors,
) -> None:
    """Verify running assessments can be calculated."""
    assessment = RiskAssessment(
        risk_id=risk.risk_id,
        status=RiskAssessmentStatus.RUNNING,
    )

    result = calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
    )

    assert result.status == RiskAssessmentStatus.COMPLETED


@pytest.mark.parametrize(
    "status",
    [
        RiskAssessmentStatus.COMPLETED,
        RiskAssessmentStatus.FAILED,
    ],
)
def test_calculate_risk_assessment_rejects_terminal_status(
    risk: Risk,
    classification: RiskClassification,
    factors: RiskScoringFactors,
    status: RiskAssessmentStatus,
) -> None:
    """Verify terminal assessment states are rejected."""
    assessment = RiskAssessment(
        risk_id=risk.risk_id,
        status=status,
    )

    with pytest.raises(ValueError, match="Only pending or running"):
        calculate_risk_assessment(
            risk,
            assessment,
            classification,
            factors,
        )


def test_calculate_risk_assessment_rejects_mismatched_assessment_id(
    risk: Risk,
    classification: RiskClassification,
    factors: RiskScoringFactors,
) -> None:
    """Verify mismatched assessment risk IDs are rejected."""
    assessment = RiskAssessment(risk_id=uuid4())

    with pytest.raises(ValueError, match="assessment risk ID"):
        calculate_risk_assessment(
            risk,
            assessment,
            classification,
            factors,
        )


def test_calculate_risk_assessment_rejects_mismatched_classification_id(
    risk: Risk,
    assessment: RiskAssessment,
    factors: RiskScoringFactors,
) -> None:
    """Verify mismatched classification risk IDs are rejected."""
    classification = RiskClassification(
        risk_id=uuid4(),
        category=RiskCategory.NETWORK_SECURITY,
    )

    with pytest.raises(ValueError, match="classification risk ID"):
        calculate_risk_assessment(
            risk,
            assessment,
            classification,
            factors,
        )


@pytest.mark.parametrize(
    ("risk", "assessment", "classification", "factors"),
    [
        (None, None, None, None),
        ("invalid", None, None, None),
        (None, "invalid", None, None),
        (None, None, "invalid", None),
        (None, None, None, "invalid"),
    ],
)
def test_calculate_risk_assessment_rejects_invalid_input_types(
    risk: object,
    assessment: object,
    classification: object,
    factors: object,
) -> None:
    """Verify invalid input object types are rejected."""
    with pytest.raises(TypeError):
        calculate_risk_assessment(
            risk,  # type: ignore[arg-type]
            assessment,  # type: ignore[arg-type]
            classification,  # type: ignore[arg-type]
            factors,  # type: ignore[arg-type]
        )


def test_calculate_risk_assessment_preserves_metadata(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
    factors: RiskScoringFactors,
) -> None:
    """Verify source model data is preserved in result metadata."""
    result = calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
    )

    assert result.metadata["risk"] == risk.to_dict()
    assert result.metadata["assessment"] == assessment.to_dict()
    assert result.metadata["classification"] == classification.to_dict()


def test_calculate_risk_assessment_generates_default_summary(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
    factors: RiskScoringFactors,
) -> None:
    """Verify the default summary is deterministic."""
    result = calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
    )

    expected = "Risk assessment completed for " + "'Unprotected network service'."
    assert result.summary == expected


def test_calculate_risk_assessment_accepts_custom_summary(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
    factors: RiskScoringFactors,
) -> None:
    """Verify custom summaries are accepted and normalized."""
    result = calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
        summary="  Assessment completed successfully.  ",
    )

    assert result.summary == "Assessment completed successfully."


@pytest.mark.parametrize(
    ("summary", "exception"),
    [
        ("", ValueError),
        ("   ", ValueError),
        (123, TypeError),
        (False, TypeError),
    ],
)
def test_calculate_risk_assessment_rejects_invalid_summary(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
    factors: RiskScoringFactors,
    summary: object,
    exception: type[Exception],
) -> None:
    """Verify invalid summaries are rejected."""
    with pytest.raises(exception):
        calculate_risk_assessment(
            risk,
            assessment,
            classification,
            factors,
            summary=summary,  # type: ignore[arg-type]
        )


def test_calculate_risk_assessment_does_not_modify_inputs(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
    factors: RiskScoringFactors,
) -> None:
    """Verify input models remain unchanged."""
    original_risk = risk.to_dict()
    original_assessment = assessment.to_dict()
    original_classification = classification.to_dict()

    calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
    )

    assert risk.to_dict() == original_risk
    assert assessment.to_dict() == original_assessment
    assert classification.to_dict() == original_classification
    assert assessment.status == RiskAssessmentStatus.PENDING


def test_calculate_risk_assessment_result_is_immutable(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
    factors: RiskScoringFactors,
) -> None:
    """Verify the returned result is immutable."""
    result = calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
    )

    with pytest.raises(FrozenInstanceError):
        result.summary = "Modified summary"  # type: ignore[misc]


def test_calculate_risk_assessment_result_is_serializable(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
    factors: RiskScoringFactors,
) -> None:
    """Verify the result supports JSON serialization."""
    result = calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
    )

    serialized = result.to_json()
    restored = RiskAssessmentResult.from_json(serialized)

    assert restored == result
    assert restored.risk_score == result.risk_score


def test_calculate_risk_assessment_accepts_zero_score(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
) -> None:
    """Verify zero-valued scoring factors are handled correctly."""
    factors = RiskScoringFactors(
        likelihood=0.0,
        impact=0.0,
    )

    result = calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
    )

    assert result.risk_score is not None
    assert result.risk_score.score == 0.0


def test_calculate_risk_assessment_accepts_maximum_score(
    risk: Risk,
    assessment: RiskAssessment,
    classification: RiskClassification,
) -> None:
    """Verify maximum-valued scoring factors are handled correctly."""
    factors = RiskScoringFactors(
        likelihood=1.0,
        impact=10.0,
    )

    result = calculate_risk_assessment(
        risk,
        assessment,
        classification,
        factors,
    )

    assert result.risk_score is not None
    assert result.risk_score.score == 10.0
