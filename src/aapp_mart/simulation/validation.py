"""Shared validation helpers for simulation models."""

from collections.abc import Mapping
from typing import Any, cast


def create_parameters() -> dict[str, Any]:
    """Create an empty parameters dictionary."""
    return {}


def validate_string(
    value: object,
    field_name: str,
    *,
    allow_empty: bool = True,
) -> None:
    """Validate a string field."""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string.")

    if not allow_empty and not value.strip():
        raise ValueError(f"{field_name} cannot be empty.")


def validate_parameters(
    value: object,
    field_name: str,
) -> Mapping[str, Any]:
    """Validate and return a parameters mapping."""
    if not isinstance(value, Mapping):
        raise ValueError(f"{field_name} must be a mapping.")

    return cast(Mapping[str, Any], value)
