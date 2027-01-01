"""Tests for deterministic risk severity classification."""

import pytest

from aapp_mart.risk.severity import classify_risk_severity
from aapp_mart.shared.constants import Severity


def test_classify_risk_severity_returns_expected_level() -> None:
    """Verify risk scores map to their expected severity levels."""
    test_cases: tuple[tuple[float, Severity], ...] = (
        (0.0, Severity.INFO),
        (0.0001, Severity.LOW),
        (3.9999, Severity.LOW),
        (4.0, Severity.MEDIUM),
        (6.9999, Severity.MEDIUM),
        (7.0, Severity.HIGH),
        (8.9999, Severity.HIGH),
        (9.0, Severity.CRITICAL),
        (10.0, Severity.CRITICAL),
    )

    for score, expected in test_cases:
        assert classify_risk_severity(score) == expected


def test_classify_risk_severity_rejects_invalid_scores() -> None:
    """Verify out-of-range and non-finite scores are rejected."""
    invalid_scores = (
        -0.1,
        10.1,
        float("nan"),
        float("inf"),
        float("-inf"),
    )

    for score in invalid_scores:
        with pytest.raises(ValueError):
            classify_risk_severity(score)


def test_classify_risk_severity_rejects_unsupported_types() -> None:
    """Verify unsupported score types are rejected."""
    unsupported_scores: tuple[object, ...] = (
        "5.0",
        None,
        True,
        False,
        object(),
    )

    for score in unsupported_scores:
        with pytest.raises(TypeError):
            classify_risk_severity(score)


def test_classify_risk_severity_is_deterministic() -> None:
    """Verify identical scores always produce identical results."""
    score = 7.5
    results = [classify_risk_severity(score) for _ in range(5)]

    assert all(result == Severity.HIGH for result in results)
