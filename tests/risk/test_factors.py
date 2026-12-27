"""Tests for risk scoring factors."""

from dataclasses import FrozenInstanceError
from typing import cast

import pytest

from aapp_mart.risk.factors import RiskScoringFactors


@pytest.mark.parametrize(
    ("likelihood", "impact"),
    [
        (0.0, 0.0),
        (1.0, 10.0),
        (0.5, 5.0),
        (0.25, 8.0),
    ],
)
def test_risk_scoring_factors_accept_valid_values(
    likelihood: float,
    impact: float,
) -> None:
    """Accept valid likelihood and impact values."""
    factors = RiskScoringFactors(
        likelihood=likelihood,
        impact=impact,
    )

    assert factors.likelihood == likelihood
    assert factors.impact == impact


def test_risk_scoring_factors_normalize_integer_values() -> None:
    """Normalize integer inputs to float values."""
    factors = RiskScoringFactors(
        likelihood=1,
        impact=10,
    )

    assert factors.likelihood == 1.0
    assert factors.impact == 10.0
    assert isinstance(factors.likelihood, float)
    assert isinstance(factors.impact, float)


def test_risk_scoring_factors_are_immutable() -> None:
    """Prevent modification of frozen scoring factors."""
    factors = RiskScoringFactors(
        likelihood=0.5,
        impact=5.0,
    )

    with pytest.raises(FrozenInstanceError):
        factors.likelihood = 0.8  # type: ignore[misc]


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
def test_likelihood_rejects_invalid_types(value: object) -> None:
    """Reject unsupported likelihood input types."""
    with pytest.raises(TypeError):
        RiskScoringFactors(
            likelihood=cast(float, value),
            impact=5.0,
        )


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        "5.0",
        None,
        1 + 2j,
        object(),
    ],
)
def test_impact_rejects_invalid_types(value: object) -> None:
    """Reject unsupported impact input types."""
    with pytest.raises(TypeError):
        RiskScoringFactors(
            likelihood=0.5,
            impact=cast(float, value),
        )


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_likelihood_rejects_non_finite_values(
    value: float,
) -> None:
    """Reject non-finite likelihood values."""
    with pytest.raises(ValueError):
        RiskScoringFactors(
            likelihood=value,
            impact=5.0,
        )


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_impact_rejects_non_finite_values(
    value: float,
) -> None:
    """Reject non-finite impact values."""
    with pytest.raises(ValueError):
        RiskScoringFactors(
            likelihood=0.5,
            impact=value,
        )


@pytest.mark.parametrize(
    "value",
    [
        -0.1,
        1.1,
    ],
)
def test_likelihood_rejects_out_of_range_values(
    value: float,
) -> None:
    """Reject likelihood values outside the allowed range."""
    with pytest.raises(ValueError):
        RiskScoringFactors(
            likelihood=value,
            impact=5.0,
        )


@pytest.mark.parametrize(
    "value",
    [
        -0.1,
        10.1,
    ],
)
def test_impact_rejects_out_of_range_values(
    value: float,
) -> None:
    """Reject impact values outside the allowed range."""
    with pytest.raises(ValueError):
        RiskScoringFactors(
            likelihood=0.5,
            impact=value,
        )
