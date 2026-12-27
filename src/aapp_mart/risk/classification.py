"""Risk classification models and utilities."""

from __future__ import annotations

import json
import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timezone
from types import MappingProxyType
from typing import Any, Self, cast
from uuid import UUID

from aapp_mart.risk.categories import RiskCategory
from aapp_mart.shared.validators import require_json_compatible


def _empty_mapping() -> Mapping[str, Any]:
    """Create an empty mapping."""
    return {}


def _as_mapping(value: object) -> Mapping[object, Any]:
    """Convert a mapping into an explicitly typed mapping."""
    if not isinstance(value, Mapping):
        raise TypeError("Value must be a mapping.")

    return cast(Mapping[object, Any], value)


def _validate_uuid(value: object) -> UUID:
    """Validate a risk identifier."""
    if not isinstance(value, UUID):
        raise TypeError("Risk ID must be a UUID.")
    return value


def _validate_category(value: object) -> RiskCategory:
    """Validate a risk category."""
    if not isinstance(value, RiskCategory):
        raise TypeError("Category must be a RiskCategory.")
    return value


def _validate_datetime(value: object) -> datetime:
    """Validate and normalize a timezone-aware datetime to UTC."""
    if not isinstance(value, datetime):
        raise TypeError("Classification timestamp must be a datetime.")

    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Classification timestamp must be timezone-aware.")

    return value.astimezone(timezone.utc)


def _validate_mapping(
    value: object,
    field_name: str,
) -> Mapping[str, Any]:
    """Validate and protect a mapping."""
    source = _as_mapping(value)
    normalized: dict[str, Any] = {}

    for key, item in source.items():
        if not isinstance(key, str):
            raise TypeError(f"{field_name} keys must be strings.")
        normalized[key] = item

    return MappingProxyType(normalized)


def _to_json_compatible(value: object) -> Any:
    """Convert supported values into JSON-compatible structures."""
    if isinstance(value, Mapping):
        source = cast(Mapping[object, Any], value)
        result: dict[str, Any] = {}

        for key, item in source.items():
            if not isinstance(key, str):
                raise TypeError("JSON object keys must be strings.")
            result[key] = _to_json_compatible(item)

        return result

    if isinstance(value, (list, tuple)):
        items = cast(Iterable[Any], value)
        return [_to_json_compatible(item) for item in items]

    if value is None or isinstance(value, (str, bool, int)):
        return value

    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Non-finite numbers are invalid JSON values.")
        return value

    raise TypeError(f"Unsupported classification value: {type(value).__name__}.")


def _validate_payload(value: object) -> Mapping[str, Any]:
    """Validate a serialized classification payload."""
    payload = _as_mapping(value)

    if any(not isinstance(key, str) for key in payload):
        raise TypeError("Classification keys must be strings.")

    expected_keys = {
        "risk_id",
        "category",
        "context",
        "classified_at",
        "metadata",
    }

    if set(payload) != expected_keys:
        raise ValueError("Missing or unexpected classification fields.")

    normalized: dict[str, Any] = {}

    for key, item in payload.items():
        if isinstance(key, str):
            normalized[key] = item

    return normalized


def _parse_uuid(value: object) -> UUID:
    """Parse a UUID from its serialized representation."""
    if not isinstance(value, str):
        raise TypeError("Risk ID must be a string.")

    try:
        return UUID(value)
    except ValueError as exc:
        raise ValueError("Risk ID must contain a valid UUID.") from exc


def _parse_category(value: object) -> RiskCategory:
    """Parse a supported risk category."""
    if not isinstance(value, str):
        raise TypeError("Category must be a string.")

    try:
        return RiskCategory(value)
    except ValueError as exc:
        raise ValueError(f"Unsupported risk category: {value}.") from exc


def _parse_datetime(value: object) -> datetime:
    """Parse an ISO 8601 classification timestamp."""
    if not isinstance(value, str):
        raise TypeError("Classification timestamp must be a string.")

    try:
        timestamp = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("Invalid ISO 8601 classification timestamp.") from exc

    return _validate_datetime(timestamp)


@dataclass(frozen=True, slots=True)
class RiskClassification:
    """Represent the classification of an identified security risk."""

    risk_id: UUID
    category: RiskCategory
    context: Mapping[str, Any] = field(default_factory=_empty_mapping)
    classified_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Mapping[str, Any] = field(default_factory=_empty_mapping)

    def __post_init__(self) -> None:
        """Validate and protect classification data."""
        object.__setattr__(
            self,
            "risk_id",
            _validate_uuid(self.risk_id),
        )
        object.__setattr__(
            self,
            "category",
            _validate_category(self.category),
        )
        object.__setattr__(
            self,
            "context",
            _validate_mapping(self.context, "Context"),
        )
        object.__setattr__(
            self,
            "classified_at",
            _validate_datetime(self.classified_at),
        )
        object.__setattr__(
            self,
            "metadata",
            _validate_mapping(self.metadata, "Metadata"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible classification representation."""
        return {
            "risk_id": str(self.risk_id),
            "category": self.category.value,
            "context": require_json_compatible(
                self.context,
                "Non-finite numbers are invalid JSON values.",
                "Unsupported classification value: {}.",
            ),
            "classified_at": self.classified_at.isoformat(),
            "metadata": require_json_compatible(
                self.metadata,
                "Non-finite numbers are invalid JSON values.",
                "Unsupported classification value: {}.",
            ),
        }

    def to_json(self) -> str:
        """Serialize classification data into deterministic JSON."""
        return json.dumps(
            self.to_dict(),
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )

    @classmethod
    def from_dict(cls, value: object) -> Self:
        """Create a classification from serialized dictionary data."""
        payload = _validate_payload(value)

        return cls(
            risk_id=_parse_uuid(payload["risk_id"]),
            category=_parse_category(payload["category"]),
            context=payload["context"],
            classified_at=_parse_datetime(payload["classified_at"]),
            metadata=payload["metadata"],
        )

    @classmethod
    def from_json(cls, value: str) -> Self:
        """Create a classification from a JSON string."""
        return cls.from_dict(json.loads(value))


__all__ = ["RiskClassification"]
