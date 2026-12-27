"""Shared input validation helpers for AAPP-MART components."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from typing import Any, TypeGuard, cast


def _is_list(value: Any) -> TypeGuard[list[Any]]:
    """Check whether a value is a list."""
    return isinstance(value, list)


def require_non_empty_string(value: Any, field_name: str) -> str:
    """Validate that a field is a non-empty string."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string.")

    clean = value.strip()

    if not clean:
        raise ValueError(f"{field_name} must not be empty.")

    return clean


def require_mapping(value: Any, field_name: str) -> dict[str, Any]:
    """Validate that a field is a dictionary-like mapping."""
    if not isinstance(value, dict):
        raise TypeError(f"{field_name} must be a mapping.")

    return cast(dict[str, Any], value)


def require_list(value: Any, field_name: str) -> list[Any]:
    """Validate that a field is a list."""
    if not _is_list(value):
        raise TypeError(f"{field_name} must be a list.")

    return value


def require_bounded_number(
    value: object,
    field_name: str,
    minimum: float,
    maximum: float,
) -> float:
    """Validate a finite numeric value within an inclusive range."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{field_name} must be a numeric value.")

    normalized = float(value)

    if not math.isfinite(normalized):
        raise ValueError(f"{field_name} must be finite.")

    if not minimum <= normalized <= maximum:
        raise ValueError(f"{field_name} must be between {minimum} and {maximum}.")

    return normalized


def require_json_compatible(
    value: object,
    non_finite_message: str,
    unsupported_message: str,
) -> Any:
    """Convert supported values into JSON-compatible structures."""
    if isinstance(value, Mapping):
        mapping = cast(Mapping[object, Any], value)
        result: dict[str, Any] = {}

        for key, item in mapping.items():
            if not isinstance(key, str):
                raise TypeError("JSON object keys must be strings.")

            result[key] = require_json_compatible(
                item,
                non_finite_message,
                unsupported_message,
            )

        return result

    if isinstance(value, (list, tuple)):
        items = cast(Iterable[Any], value)
        return [
            require_json_compatible(
                item,
                non_finite_message,
                unsupported_message,
            )
            for item in items
        ]

    if value is None or isinstance(value, (str, bool, int)):
        return value

    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(non_finite_message)

        return value

    raise TypeError(unsupported_message.format(type(value).__name__))
