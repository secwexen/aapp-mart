"""Risk scoring factors and validation utilities."""

from dataclasses import dataclass

from aapp_mart.shared.validators import require_bounded_number


@dataclass(frozen=True, slots=True)
class RiskScoringFactors:
    """Represent validated inputs for deterministic risk scoring."""

    likelihood: float
    impact: float

    def __post_init__(self) -> None:
        """Validate risk scoring factors."""
        object.__setattr__(
            self,
            "likelihood",
            require_bounded_number(
                self.likelihood,
                "Likelihood",
                0.0,
                1.0,
            ),
        )
        object.__setattr__(
            self,
            "impact",
            require_bounded_number(
                self.impact,
                "Impact",
                0.0,
                10.0,
            ),
        )


__all__ = ["RiskScoringFactors"]
