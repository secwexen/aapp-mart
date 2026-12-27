"""Tests for risk classification models."""

import json
from datetime import datetime, timedelta, timezone
from types import MappingProxyType
from typing import Any, MutableMapping, cast
from uuid import UUID, uuid4

import pytest

from aapp_mart.risk.categories import RiskCategory
from aapp_mart.risk.classification import RiskClassification


def create_classification(**overrides: Any) -> RiskClassification:
    """Create a valid risk classification."""
    values: dict[str, Any] = {
        "risk_id": uuid4(),
        "category": RiskCategory.NETWORK_SECURITY,
    }
    values.update(overrides)

    return RiskClassification(**values)


def test_classification_creation() -> None:
    """Create a valid risk classification."""
    classification = create_classification()

    assert isinstance(classification.risk_id, UUID)
    assert classification.category == RiskCategory.NETWORK_SECURITY
    assert classification.context == {}
    assert classification.metadata == {}
    assert classification.classified_at.tzinfo == timezone.utc


def test_classification_accepts_custom_risk_id() -> None:
    """Accept a caller-provided risk identifier."""
    risk_id = uuid4()
    classification = create_classification(risk_id=risk_id)

    assert classification.risk_id == risk_id


@pytest.mark.parametrize("category", list(RiskCategory))
def test_classification_accepts_all_categories(
    category: RiskCategory,
) -> None:
    """Accept every supported risk category."""
    classification = create_classification(category=category)

    assert classification.category == category


def test_classification_rejects_invalid_risk_id() -> None:
    """Reject a risk identifier that is not a UUID."""
    with pytest.raises(TypeError, match="Risk ID"):
        create_classification(risk_id="invalid-uuid")


def test_classification_rejects_unsupported_category() -> None:
    """Reject a category outside the supported enumeration."""
    with pytest.raises(TypeError, match="RiskCategory"):
        create_classification(category="unknown")


def test_classification_rejects_non_mapping_context() -> None:
    """Reject context that is not a mapping."""
    with pytest.raises(TypeError, match="must be a mapping"):
        create_classification(context=["invalid"])


def test_classification_rejects_non_string_context_keys() -> None:
    """Reject context containing non-string keys."""
    with pytest.raises(TypeError, match="Context keys must be strings"):
        create_classification(context={1: "invalid"})


def test_classification_context_is_immutable() -> None:
    """Protect context from external top-level modification."""
    context: dict[str, Any] = {"asset": "server-01"}

    classification = create_classification(context=context)
    context["asset"] = "server-02"

    assert classification.context["asset"] == "server-01"
    assert isinstance(classification.context, MappingProxyType)

    mutable_context = cast(
        MutableMapping[str, Any],
        classification.context,
    )

    with pytest.raises(TypeError):
        mutable_context["asset"] = "server-03"


def test_classification_rejects_non_mapping_metadata() -> None:
    """Reject metadata that is not a mapping."""
    with pytest.raises(TypeError, match="must be a mapping"):
        create_classification(metadata=["invalid"])


def test_classification_rejects_non_string_metadata_keys() -> None:
    """Reject metadata containing non-string keys."""
    with pytest.raises(TypeError, match="Metadata keys must be strings"):
        create_classification(metadata={1: "invalid"})


def test_classification_metadata_is_immutable() -> None:
    """Protect metadata from external top-level modification."""
    metadata: dict[str, Any] = {"source": "simulation"}

    classification = create_classification(metadata=metadata)
    metadata["source"] = "external"

    assert classification.metadata["source"] == "simulation"
    assert isinstance(classification.metadata, MappingProxyType)


def test_classification_rejects_naive_datetime() -> None:
    """Reject timestamps without timezone information."""
    with pytest.raises(ValueError, match="timezone-aware"):
        create_classification(
            classified_at=datetime(2026, 1, 1),
        )


def test_classification_rejects_non_datetime_timestamp() -> None:
    """Reject timestamps that are not datetime objects."""
    with pytest.raises(TypeError, match="must be a datetime"):
        create_classification(classified_at="2026-01-01")


def test_classification_normalizes_timestamp_to_utc() -> None:
    """Convert timezone-aware timestamps to UTC."""
    timestamp = datetime(
        2026,
        1,
        1,
        12,
        0,
        tzinfo=timezone(timedelta(hours=1)),
    )

    classification = create_classification(
        classified_at=timestamp,
    )

    assert classification.classified_at == datetime(
        2026,
        1,
        1,
        11,
        0,
        tzinfo=timezone.utc,
    )


def test_classification_is_frozen() -> None:
    """Prevent modification of classification fields."""
    classification = create_classification()

    with pytest.raises(AttributeError):
        setattr(
            classification,
            "category",
            RiskCategory.DATA_SECURITY,
        )


def test_classification_to_dict() -> None:
    """Serialize classification fields into a dictionary."""
    risk_id = uuid4()
    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)

    classification = create_classification(
        risk_id=risk_id,
        category=RiskCategory.APPLICATION_SECURITY,
        context={"asset": "web-server"},
        classified_at=timestamp,
        metadata={"source": "simulation"},
    )

    result = classification.to_dict()

    assert result == {
        "risk_id": str(risk_id),
        "category": "application_security",
        "context": {"asset": "web-server"},
        "classified_at": timestamp.isoformat(),
        "metadata": {"source": "simulation"},
    }


def test_classification_from_dict() -> None:
    """Restore a classification from dictionary data."""
    classification = create_classification(
        category=RiskCategory.CLOUD_SECURITY,
        context={"provider": "cloud"},
        metadata={"source": "simulation"},
    )

    restored = RiskClassification.from_dict(
        classification.to_dict(),
    )

    assert restored == classification


def test_classification_json_round_trip() -> None:
    """Restore a classification from its JSON representation."""
    classification = create_classification(
        category=RiskCategory.DATA_SECURITY,
        context={"asset": "database"},
        metadata={"region": "World"},
    )

    serialized = classification.to_json()
    restored = RiskClassification.from_json(serialized)

    assert restored == classification
    assert restored.to_json() == serialized


def test_classification_json_is_deterministic() -> None:
    """Produce consistent JSON for identical classification data."""
    risk_id = uuid4()
    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)

    first = create_classification(
        risk_id=risk_id,
        context={"z": 1, "a": 2},
        classified_at=timestamp,
        metadata={"second": 2, "first": 1},
    )
    second = create_classification(
        risk_id=risk_id,
        context={"a": 2, "z": 1},
        classified_at=timestamp,
        metadata={"first": 1, "second": 2},
    )

    assert first.to_json() == second.to_json()


def test_classification_rejects_incomplete_dict() -> None:
    """Reject serialized data with missing fields."""
    data = create_classification().to_dict()
    data.pop("category")

    with pytest.raises(ValueError, match="classification fields"):
        RiskClassification.from_dict(data)


def test_classification_rejects_unexpected_dict_fields() -> None:
    """Reject serialized data with unexpected fields."""
    data = create_classification().to_dict()
    data["unexpected"] = "value"

    with pytest.raises(ValueError, match="classification fields"):
        RiskClassification.from_dict(data)


def test_classification_rejects_non_mapping_dict() -> None:
    """Reject serialized data that is not a mapping."""
    with pytest.raises(TypeError, match="must be a mapping"):
        RiskClassification.from_dict(["invalid"])


def test_classification_rejects_non_string_dict_keys() -> None:
    """Reject serialized data containing non-string keys."""
    data: dict[Any, Any] = create_classification().to_dict()
    data[1] = "invalid"

    with pytest.raises(TypeError, match="keys must be strings"):
        RiskClassification.from_dict(data)


def test_classification_rejects_invalid_serialized_uuid() -> None:
    """Reject an invalid UUID in serialized classification data."""
    data = create_classification().to_dict()
    data["risk_id"] = "invalid-uuid"

    with pytest.raises(ValueError, match="valid UUID"):
        RiskClassification.from_dict(data)


def test_classification_rejects_unsupported_serialized_category() -> None:
    """Reject an unsupported category in serialized data."""
    data = create_classification().to_dict()
    data["category"] = "unknown_category"

    with pytest.raises(ValueError, match="Unsupported risk category"):
        RiskClassification.from_dict(data)


def test_classification_rejects_invalid_serialized_datetime() -> None:
    """Reject an invalid timestamp in serialized data."""
    data = create_classification().to_dict()
    data["classified_at"] = "invalid-timestamp"

    with pytest.raises(ValueError, match="ISO 8601"):
        RiskClassification.from_dict(data)


def test_classification_rejects_naive_serialized_datetime() -> None:
    """Reject a serialized timestamp without timezone information."""
    data = create_classification().to_dict()
    data["classified_at"] = "2026-01-01T00:00:00"

    with pytest.raises(ValueError, match="timezone-aware"):
        RiskClassification.from_dict(data)


def test_classification_rejects_unsupported_context_value() -> None:
    """Reject context values that cannot be serialized to JSON."""
    classification = create_classification(
        context={"identifier": uuid4()},
    )

    with pytest.raises(TypeError, match="Unsupported classification value"):
        classification.to_dict()


def test_classification_rejects_unsupported_metadata_value() -> None:
    """Reject metadata values that cannot be serialized to JSON."""
    classification = create_classification(
        metadata={"identifier": uuid4()},
    )

    with pytest.raises(TypeError, match="Unsupported classification value"):
        classification.to_dict()


def test_classification_rejects_non_finite_context_number() -> None:
    """Reject non-finite floating-point context values."""
    classification = create_classification(
        context={"score": float("nan")},
    )

    with pytest.raises(ValueError, match="Non-finite numbers"):
        classification.to_dict()


def test_classification_rejects_non_finite_metadata_number() -> None:
    """Reject non-finite floating-point metadata values."""
    classification = create_classification(
        metadata={"score": float("inf")},
    )

    with pytest.raises(ValueError, match="Non-finite numbers"):
        classification.to_dict()


def test_classification_rejects_invalid_json() -> None:
    """Reject malformed JSON input."""
    with pytest.raises(json.JSONDecodeError):
        RiskClassification.from_json("{invalid-json}")
