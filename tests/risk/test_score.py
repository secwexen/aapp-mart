"""Tests for the RiskScore model."""

from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from aapp_mart.risk.models import RiskScore


@pytest.mark.parametrize(
    ("likelihood", "impact", "score"),
    [
        (0.0, 0.0, 0.0),
        (1.0, 10.0, 10.0),
        (0.5, 8.0, 4.0),
        (0.25, 8.0, 2.0),
        (0.8, 7.5, 6.0),
    ],
)
def test_risk_score_accepts_valid_values(
    likelihood: float,
    impact: float,
    score: float,
) -> None:
    """Accept valid risk scoring values."""
    result = RiskScore(
        likelihood=likelihood,
        impact=impact,
        score=score,
    )

    assert result.likelihood == likelihood
    assert result.impact == impact
    assert result.score == score


def test_risk_score_normalizes_integer_values() -> None:
    """Normalize integer inputs to floats."""
    result = RiskScore(
        likelihood=1,
        impact=10,
        score=10,
    )

    assert result.likelihood == 1.0
    assert result.impact == 10.0
    assert result.score == 10.0


def test_risk_score_is_immutable() -> None:
    """Prevent modification of risk score values."""
    result = RiskScore(
        likelihood=0.5,
        impact=8.0,
        score=4.0,
    )

    with pytest.raises(FrozenInstanceError):
        result.score = 5.0  # type: ignore[misc]


@pytest.mark.parametrize(
    ("likelihood", "impact", "score"),
    [
        (0.5, 8.0, 5.0),
        (1.0, 10.0, 9.0),
        (0.25, 8.0, 3.0),
    ],
)
def test_risk_score_rejects_inconsistent_score(
    likelihood: float,
    impact: float,
    score: float,
) -> None:
    """Reject scores inconsistent with their input factors."""
    with pytest.raises(ValueError):
        RiskScore(
            likelihood=likelihood,
            impact=impact,
            score=score,
        )


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        "0.5",
        None,
        1 + 2j,
        object(),
    ],
)
def test_risk_score_rejects_invalid_likelihood_types(
    value: Any,
) -> None:
    """Reject unsupported likelihood types."""
    with pytest.raises(TypeError):
        RiskScore(
            likelihood=value,
            impact=8.0,
            score=4.0,
        )


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        "8.0",
        None,
        1 + 2j,
        object(),
    ],
)
def test_risk_score_rejects_invalid_impact_types(
    value: Any,
) -> None:
    """Reject unsupported impact types."""
    with pytest.raises(TypeError):
        RiskScore(
            likelihood=0.5,
            impact=value,
            score=4.0,
        )


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        "4.0",
        None,
        1 + 2j,
        object(),
    ],
)
def test_risk_score_rejects_invalid_score_types(
    value: Any,
) -> None:
    """Reject unsupported score types."""
    with pytest.raises(TypeError):
        RiskScore(
            likelihood=0.5,
            impact=8.0,
            score=value,
        )


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_risk_score_rejects_non_finite_likelihood(
    value: float,
) -> None:
    """Reject non-finite likelihood values."""
    with pytest.raises(ValueError):
        RiskScore(
            likelihood=value,
            impact=8.0,
            score=0.0,
        )


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_risk_score_rejects_non_finite_impact(
    value: float,
) -> None:
    """Reject non-finite impact values."""
    with pytest.raises(ValueError):
        RiskScore(
            likelihood=0.5,
            impact=value,
            score=0.0,
        )


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_risk_score_rejects_non_finite_score(
    value: float,
) -> None:
    """Reject non-finite calculated scores."""
    with pytest.raises(ValueError):
        RiskScore(
            likelihood=0.5,
            impact=8.0,
            score=value,
        )


@pytest.mark.parametrize("value", [-0.1, 1.1])
def test_risk_score_rejects_out_of_range_likelihood(
    value: float,
) -> None:
    """Reject likelihood outside the supported range."""
    with pytest.raises(ValueError):
        RiskScore(
            likelihood=value,
            impact=8.0,
            score=0.0,
        )


@pytest.mark.parametrize("value", [-0.1, 10.1])
def test_risk_score_rejects_out_of_range_impact(
    value: float,
) -> None:
    """Reject impact outside the supported range."""
    with pytest.raises(ValueError):
        RiskScore(
            likelihood=0.5,
            impact=value,
            score=0.0,
        )


@pytest.mark.parametrize("value", [-0.1, 10.1])
def test_risk_score_rejects_out_of_range_score(
    value: float,
) -> None:
    """Reject calculated scores outside the supported range."""
    with pytest.raises(ValueError):
        RiskScore(
            likelihood=0.5,
            impact=8.0,
            score=value,
        )


def test_risk_score_to_dict() -> None:
    """Serialize a risk score to a dictionary."""
    result = RiskScore(
        likelihood=0.5,
        impact=8.0,
        score=4.0,
    )

    assert result.to_dict() == {
        "likelihood": 0.5,
        "impact": 8.0,
        "score": 4.0,
    }


def test_risk_score_json_round_trip() -> None:
    """Preserve risk score values during JSON serialization."""
    result = RiskScore(
        likelihood=0.5,
        impact=8.0,
        score=4.0,
    )

    restored = RiskScore.from_json(result.to_json())

    assert restored == result


def test_risk_score_json_is_deterministic() -> None:
    """Produce identical JSON for identical risk scores."""
    first = RiskScore(
        likelihood=0.5,
        impact=8.0,
        score=4.0,
    )
    second = RiskScore(
        likelihood=0.5,
        impact=8.0,
        score=4.0,
    )

    assert first.to_json() == second.to_json()


def test_risk_score_from_dict_rejects_missing_fields() -> None:
    """Reject serialized data with missing fields."""
    with pytest.raises(ValueError):
        RiskScore.from_dict(
            {
                "likelihood": 0.5,
                "impact": 8.0,
            }
        )


def test_risk_score_from_dict_rejects_unexpected_fields() -> None:
    """Reject serialized data with unexpected fields."""
    with pytest.raises(ValueError):
        RiskScore.from_dict(
            {
                "likelihood": 0.5,
                "impact": 8.0,
                "score": 4.0,
                "extra": "invalid",
            }
        )


def test_risk_score_from_json_rejects_invalid_json() -> None:
    """Reject malformed JSON input."""
    with pytest.raises(ValueError):
        RiskScore.from_json("{invalid json}")
