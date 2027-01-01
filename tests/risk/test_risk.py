"""Tests for core risk assessment data models."""

import json
from datetime import datetime, timedelta, timezone
from types import MappingProxyType
from typing import Any, MutableMapping, cast
from uuid import UUID, uuid4

import pytest

from aapp_mart.risk.models import Risk, RiskAssessment, RiskAssessmentResult, RiskAssessmentStatus, RiskScore
from aapp_mart.shared.constants import Severity


def create_risk(**overrides: Any) -> Risk:
    """Create a valid security risk."""
    values: dict[str, Any] = {
        "title": "Unauthorized Access",
        "description": "Unauthorized access to a sensitive resource.",
    }
    values.update(overrides)

    return Risk(**values)


def create_assessment(**overrides: Any) -> RiskAssessment:
    """Create a valid risk assessment."""
    values: dict[str, Any] = {
        "risk_id": uuid4(),
    }
    values.update(overrides)

    return RiskAssessment(**values)


def test_risk_creation() -> None:
    """Create a valid security risk."""
    risk = create_risk()

    assert isinstance(risk.risk_id, UUID)
    assert risk.title == "Unauthorized Access"
    assert risk.description == ("Unauthorized access to a sensitive resource.")
    assert risk.created_at.tzinfo == timezone.utc
    assert risk.metadata == {}


def test_risk_generates_unique_ids() -> None:
    """Generate unique identifiers for separate risks."""
    first = create_risk()
    second = create_risk()

    assert first.risk_id != second.risk_id


def test_risk_accepts_custom_id() -> None:
    """Accept a caller-provided UUID."""
    risk_id = uuid4()
    risk = create_risk(risk_id=risk_id)

    assert risk.risk_id == risk_id


@pytest.mark.parametrize(
    "title",
    ["", " ", "\t"],
)
def test_risk_rejects_empty_title(title: str) -> None:
    """Reject titles containing only whitespace."""
    with pytest.raises(ValueError, match="Risk title"):
        create_risk(title=title)


def test_risk_rejects_non_string_title() -> None:
    """Reject a title that is not a string."""
    with pytest.raises(TypeError, match="Risk title"):
        create_risk(title=123)


def test_risk_normalizes_title() -> None:
    """Strip surrounding whitespace from the title."""
    risk = create_risk(title="  Unauthorized Access  ")

    assert risk.title == "Unauthorized Access"


def test_risk_accepts_empty_description() -> None:
    """Allow an empty risk description."""
    risk = create_risk(description="")

    assert risk.description == ""


def test_risk_rejects_non_string_description() -> None:
    """Reject a description that is not a string."""
    with pytest.raises(TypeError, match="Risk description"):
        create_risk(description=123)


def test_risk_rejects_invalid_uuid() -> None:
    """Reject a risk identifier that is not a UUID."""
    with pytest.raises(TypeError, match="Risk ID"):
        create_risk(risk_id="invalid-uuid")


def test_risk_rejects_naive_datetime() -> None:
    """Reject timestamps without timezone information."""
    with pytest.raises(ValueError, match="timezone-aware"):
        create_risk(created_at=datetime(2026, 1, 1))


def test_risk_rejects_non_datetime_timestamp() -> None:
    """Reject timestamps that are not datetime objects."""
    with pytest.raises(TypeError, match="Creation timestamp"):
        create_risk(created_at="2026-01-01")


def test_risk_normalizes_timestamp_to_utc() -> None:
    """Convert timezone-aware timestamps to UTC."""
    timestamp = datetime(
        2026,
        1,
        1,
        9,
        0,
        tzinfo=timezone(timedelta(hours=2)),
    )

    risk = create_risk(created_at=timestamp)

    assert risk.created_at == datetime(
        2026,
        1,
        1,
        7,
        0,
        tzinfo=timezone.utc,
    )


def test_risk_metadata_is_immutable() -> None:
    """Protect risk metadata from external modification."""
    metadata: dict[str, Any] = {"environment": "production"}

    risk = create_risk(metadata=metadata)
    metadata["environment"] = "development"

    assert risk.metadata["environment"] == "production"
    assert isinstance(risk.metadata, MappingProxyType)

    mutable_metadata = cast(
        MutableMapping[str, Any],
        risk.metadata,
    )

    with pytest.raises(TypeError):
        mutable_metadata["environment"] = "development"


def test_risk_rejects_non_mapping_metadata() -> None:
    """Reject metadata that is not a mapping."""
    with pytest.raises(TypeError, match="Metadata must be a mapping"):
        create_risk(metadata=["invalid"])


def test_risk_rejects_non_string_metadata_keys() -> None:
    """Reject metadata containing non-string keys."""
    with pytest.raises(TypeError, match="Metadata keys must be strings"):
        create_risk(metadata={1: "invalid"})


def test_risk_is_frozen() -> None:
    """Prevent modification of risk model fields."""
    risk = create_risk()

    with pytest.raises(AttributeError):
        setattr(risk, "title", "Modified")


def test_risk_assessment_creation() -> None:
    """Create a valid risk assessment."""
    risk_id = uuid4()
    assessment = create_assessment(risk_id=risk_id)

    assert assessment.risk_id == risk_id
    assert isinstance(assessment.assessment_id, UUID)
    assert assessment.status == RiskAssessmentStatus.PENDING
    assert assessment.assessed_at.tzinfo == timezone.utc
    assert assessment.metadata == {}


def test_risk_assessment_generates_unique_ids() -> None:
    """Generate unique identifiers for separate assessments."""
    risk_id = uuid4()

    first = create_assessment(risk_id=risk_id)
    second = create_assessment(risk_id=risk_id)

    assert first.assessment_id != second.assessment_id


def test_risk_assessment_rejects_invalid_risk_id() -> None:
    """Reject a risk identifier that is not a UUID."""
    with pytest.raises(TypeError, match="Risk ID"):
        create_assessment(risk_id="invalid-uuid")


def test_risk_assessment_rejects_invalid_assessment_id() -> None:
    """Reject an assessment identifier that is not a UUID."""
    with pytest.raises(TypeError, match="Assessment ID"):
        create_assessment(assessment_id="invalid-uuid")


@pytest.mark.parametrize(
    "status",
    [
        RiskAssessmentStatus.PENDING,
        RiskAssessmentStatus.RUNNING,
        RiskAssessmentStatus.COMPLETED,
        RiskAssessmentStatus.FAILED,
    ],
)
def test_risk_assessment_accepts_valid_status(
    status: RiskAssessmentStatus,
) -> None:
    """Accept every defined assessment lifecycle state."""
    assessment = create_assessment(status=status)

    assert assessment.status == status


def test_risk_assessment_rejects_invalid_status() -> None:
    """Reject values outside the assessment status enum."""
    with pytest.raises(TypeError, match="RiskAssessmentStatus"):
        create_assessment(status="COMPLETED")


def test_risk_assessment_rejects_naive_datetime() -> None:
    """Reject assessment timestamps without timezone information."""
    with pytest.raises(ValueError, match="timezone-aware"):
        create_assessment(assessed_at=datetime(2026, 1, 1))


def test_risk_assessment_rejects_non_datetime_timestamp() -> None:
    """Reject assessment timestamps that are not datetime objects."""
    with pytest.raises(TypeError, match="Assessment timestamp"):
        create_assessment(assessed_at="2026-01-01")


def test_risk_assessment_normalizes_timestamp_to_utc() -> None:
    """Convert assessment timestamps to UTC."""
    timestamp = datetime(
        2026,
        1,
        1,
        9,
        0,
        tzinfo=timezone(timedelta(hours=2)),
    )

    assessment = create_assessment(assessed_at=timestamp)

    assert assessment.assessed_at == datetime(
        2026,
        1,
        1,
        7,
        0,
        tzinfo=timezone.utc,
    )


def test_risk_assessment_metadata_is_immutable() -> None:
    """Protect assessment metadata from external modification."""
    metadata: dict[str, Any] = {"source": "simulation"}

    assessment = create_assessment(metadata=metadata)
    metadata["source"] = "external"

    assert assessment.metadata["source"] == "simulation"
    assert isinstance(assessment.metadata, MappingProxyType)

    mutable_metadata = cast(
        MutableMapping[str, Any],
        assessment.metadata,
    )

    with pytest.raises(TypeError):
        mutable_metadata["source"] = "external"


def test_risk_assessment_rejects_non_mapping_metadata() -> None:
    """Reject assessment metadata that is not a mapping."""
    with pytest.raises(TypeError, match="Metadata must be a mapping"):
        create_assessment(metadata=["invalid"])


def test_risk_assessment_is_frozen() -> None:
    """Prevent modification of assessment model fields."""
    assessment = create_assessment()

    with pytest.raises(AttributeError):
        setattr(
            assessment,
            "status",
            RiskAssessmentStatus.COMPLETED,
        )


def test_risk_assessment_status_values() -> None:
    """Expose the supported assessment lifecycle values."""
    assert RiskAssessmentStatus.PENDING.value == "PENDING"
    assert RiskAssessmentStatus.RUNNING.value == "RUNNING"
    assert RiskAssessmentStatus.COMPLETED.value == "COMPLETED"
    assert RiskAssessmentStatus.FAILED.value == "FAILED"


def test_risk_to_dict() -> None:
    """Serialize risk fields into a dictionary."""
    risk_id = uuid4()
    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)
    risk = create_risk(
        risk_id=risk_id,
        created_at=timestamp,
        metadata={"environment": "production"},
    )

    result = risk.to_dict()

    assert result == {
        "risk_id": str(risk_id),
        "title": "Unauthorized Access",
        "description": "Unauthorized access to a sensitive resource.",
        "created_at": timestamp.isoformat(),
        "metadata": {"environment": "production"},
    }


def test_risk_from_dict() -> None:
    """Restore a risk from dictionary data."""
    risk = create_risk(
        metadata={
            "environment": "production",
            "details": {"source": "simulation"},
        }
    )

    restored = Risk.from_dict(risk.to_dict())

    assert restored == risk
    assert restored.metadata == risk.metadata


def test_risk_json_round_trip() -> None:
    """Restore a risk from its JSON representation."""
    risk = create_risk(metadata={"environment": "production", "region": "World"})

    serialized = risk.to_json()
    restored = Risk.from_json(serialized)

    assert restored == risk
    assert Risk.from_json(serialized).to_json() == serialized


def test_risk_rejects_incomplete_dict() -> None:
    """Reject serialized risk data with missing fields."""
    data = create_risk().to_dict()
    data.pop("title")

    with pytest.raises(ValueError, match="missing or unexpected fields"):
        Risk.from_dict(data)


def test_risk_rejects_unexpected_dict_fields() -> None:
    """Reject serialized risk data with unexpected fields."""
    data = create_risk().to_dict()
    data["unexpected"] = "value"

    with pytest.raises(ValueError, match="missing or unexpected fields"):
        Risk.from_dict(data)


def test_risk_rejects_invalid_serialized_uuid() -> None:
    """Reject an invalid UUID in serialized risk data."""
    data = create_risk().to_dict()
    data["risk_id"] = "invalid-uuid"

    with pytest.raises(ValueError, match="valid UUID"):
        Risk.from_dict(data)


def test_risk_rejects_invalid_serialized_datetime() -> None:
    """Reject an invalid timestamp in serialized risk data."""
    data = create_risk().to_dict()
    data["created_at"] = "invalid-timestamp"

    with pytest.raises(ValueError, match="ISO 8601"):
        Risk.from_dict(data)


def test_risk_rejects_naive_serialized_datetime() -> None:
    """Reject a serialized timestamp without timezone information."""
    data = create_risk().to_dict()
    data["created_at"] = "2026-01-01T00:00:00"

    with pytest.raises(ValueError, match="timezone-aware"):
        Risk.from_dict(data)


def test_risk_rejects_unsupported_metadata_value() -> None:
    """Reject metadata values that cannot be serialized to JSON."""
    risk = create_risk(metadata={"identifier": uuid4()})

    with pytest.raises(TypeError, match="Unsupported metadata value"):
        risk.to_dict()


def test_risk_rejects_non_finite_metadata_number() -> None:
    """Reject non-finite floating-point metadata values."""
    risk = create_risk(metadata={"score": float("nan")})

    with pytest.raises(ValueError, match="Non-finite numbers"):
        risk.to_dict()


def test_risk_assessment_to_dict() -> None:
    """Serialize assessment fields into a dictionary."""
    risk_id = uuid4()
    assessment_id = uuid4()
    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)

    assessment = create_assessment(
        risk_id=risk_id,
        assessment_id=assessment_id,
        status=RiskAssessmentStatus.COMPLETED,
        assessed_at=timestamp,
        metadata={"source": "simulation"},
    )

    result = assessment.to_dict()

    assert result == {
        "risk_id": str(risk_id),
        "assessment_id": str(assessment_id),
        "status": "COMPLETED",
        "assessed_at": timestamp.isoformat(),
        "metadata": {"source": "simulation"},
    }


def test_risk_assessment_from_dict() -> None:
    """Restore an assessment from dictionary data."""
    assessment = create_assessment(
        status=RiskAssessmentStatus.COMPLETED,
        metadata={"source": "simulation"},
    )

    restored = RiskAssessment.from_dict(assessment.to_dict())

    assert restored == assessment
    assert restored.metadata == assessment.metadata


def test_risk_assessment_json_round_trip() -> None:
    """Restore an assessment from its JSON representation."""
    assessment = create_assessment(
        status=RiskAssessmentStatus.RUNNING,
        metadata={"source": "simulation", "region": "World"},
    )

    serialized = assessment.to_json()
    restored = RiskAssessment.from_json(serialized)

    assert restored == assessment
    assert RiskAssessment.from_json(serialized).to_json() == serialized


def test_risk_assessment_rejects_incomplete_dict() -> None:
    """Reject serialized assessment data with missing fields."""
    data = create_assessment().to_dict()
    data.pop("status")

    with pytest.raises(ValueError, match="missing or unexpected fields"):
        RiskAssessment.from_dict(data)


def test_risk_assessment_rejects_unexpected_dict_fields() -> None:
    """Reject serialized assessment data with unexpected fields."""
    data = create_assessment().to_dict()
    data["unexpected"] = "value"

    with pytest.raises(ValueError, match="missing or unexpected fields"):
        RiskAssessment.from_dict(data)


def test_risk_assessment_rejects_invalid_serialized_uuid() -> None:
    """Reject an invalid UUID in serialized assessment data."""
    data = create_assessment().to_dict()
    data["assessment_id"] = "invalid-uuid"

    with pytest.raises(ValueError, match="valid UUID"):
        RiskAssessment.from_dict(data)


def test_risk_assessment_rejects_invalid_serialized_status() -> None:
    """Reject an unknown status in serialized assessment data."""
    data = create_assessment().to_dict()
    data["status"] = "UNKNOWN"

    with pytest.raises(ValueError, match="Invalid risk assessment status"):
        RiskAssessment.from_dict(data)


def test_risk_assessment_rejects_invalid_serialized_datetime() -> None:
    """Reject an invalid assessment timestamp."""
    data = create_assessment().to_dict()
    data["assessed_at"] = "invalid-timestamp"

    with pytest.raises(ValueError, match="ISO 8601"):
        RiskAssessment.from_dict(data)


def test_from_json_rejects_invalid_json() -> None:
    """Reject malformed JSON input."""
    with pytest.raises(json.JSONDecodeError):
        Risk.from_json("{invalid-json}")

    with pytest.raises(json.JSONDecodeError):
        RiskAssessment.from_json("{invalid-json}")


def create_assessment_result(**overrides: Any) -> RiskAssessmentResult:
    """Create a valid risk assessment result."""
    values: dict[str, Any] = {
        "risk_id": uuid4(),
        "assessment_id": uuid4(),
        "summary": "Risk assessment completed.",
    }
    values.update(overrides)

    return RiskAssessmentResult(**values)


def test_risk_assessment_result_creation() -> None:
    """Create a valid risk assessment result."""
    result = create_assessment_result()

    assert isinstance(result.risk_id, UUID)
    assert isinstance(result.assessment_id, UUID)
    assert result.summary == "Risk assessment completed."
    assert result.status == RiskAssessmentStatus.COMPLETED
    assert not result.findings
    assert result.metadata == {}
    assert result.created_at.tzinfo == timezone.utc


def test_risk_assessment_result_derives_severity_from_score() -> None:
    """Derive severity from the calculated risk score."""
    result = create_assessment_result(
        risk_score=RiskScore(
            likelihood=0.8,
            impact=10.0,
            score=8.0,
        ),
    )

    assert result.severity == Severity.HIGH


def test_risk_assessment_result_severity_is_none_without_score() -> None:
    """Return no severity when the result has no risk score."""
    result = create_assessment_result(risk_score=None)

    assert result.severity is None


def test_risk_assessment_result_accepts_custom_status() -> None:
    """Accept a valid assessment lifecycle status."""
    result = create_assessment_result(
        status=RiskAssessmentStatus.RUNNING,
    )

    assert result.status == RiskAssessmentStatus.RUNNING


@pytest.mark.parametrize(
    "field",
    ["risk_id", "assessment_id"],
)
def test_risk_assessment_result_rejects_invalid_uuid(
    field: str,
) -> None:
    """Reject identifiers that are not UUID instances."""
    with pytest.raises(TypeError):
        create_assessment_result(**{field: "invalid-uuid"})


@pytest.mark.parametrize(
    "summary",
    ["", " ", "\t"],
)
def test_risk_assessment_result_rejects_empty_summary(
    summary: str,
) -> None:
    """Reject summaries containing only whitespace."""
    with pytest.raises(ValueError, match="Assessment summary"):
        create_assessment_result(summary=summary)


def test_risk_assessment_result_rejects_non_string_summary() -> None:
    """Reject a summary that is not a string."""
    with pytest.raises(TypeError, match="Assessment summary"):
        create_assessment_result(summary=123)


def test_risk_assessment_result_normalizes_summary() -> None:
    """Strip surrounding whitespace from the summary."""
    result = create_assessment_result(summary="  Assessment completed  ")

    assert result.summary == "Assessment completed"


def test_risk_assessment_result_rejects_invalid_status() -> None:
    """Reject values outside the assessment status enum."""
    with pytest.raises(TypeError, match="RiskAssessmentStatus"):
        create_assessment_result(status="COMPLETED")


def test_risk_assessment_result_accepts_findings() -> None:
    """Accept structured finding mappings."""
    findings = [
        {
            "title": "Unauthorized Access",
            "description": "Access control weakness detected.",
        }
    ]

    result = create_assessment_result(findings=findings)

    assert len(result.findings) == 1
    assert result.findings[0]["title"] == "Unauthorized Access"
    assert isinstance(result.findings[0], MappingProxyType)


def test_risk_assessment_result_copies_findings() -> None:
    """Protect findings from external top-level modification."""
    findings = [{"title": "Initial finding"}]

    result = create_assessment_result(findings=findings)
    findings[0]["title"] = "Modified finding"

    assert result.findings[0]["title"] == "Initial finding"


def test_risk_assessment_result_findings_are_immutable() -> None:
    """Prevent modification of finding mappings."""
    result = create_assessment_result(
        findings=[{"title": "Initial finding"}],
    )

    finding = cast(
        MutableMapping[str, Any],
        result.findings[0],
    )

    with pytest.raises(TypeError):
        finding["title"] = "Modified finding"


@pytest.mark.parametrize(
    "findings",
    [
        "invalid",
        None,
        [123],
        [{1: "invalid"}],
    ],
)
def test_risk_assessment_result_rejects_invalid_findings(
    findings: Any,
) -> None:
    """Reject invalid finding collections and entries."""
    with pytest.raises((TypeError, ValueError)):
        create_assessment_result(findings=findings)


def test_risk_assessment_result_rejects_non_mapping_metadata() -> None:
    """Reject metadata that is not a mapping."""
    with pytest.raises(TypeError, match="Metadata must be a mapping"):
        create_assessment_result(metadata=["invalid"])


def test_risk_assessment_result_rejects_non_string_metadata_keys() -> None:
    """Reject metadata containing non-string keys."""
    with pytest.raises(TypeError, match="Metadata keys must be strings"):
        create_assessment_result(metadata={1: "invalid"})


def test_risk_assessment_result_metadata_is_immutable() -> None:
    """Protect result metadata from external modification."""
    metadata: dict[str, Any] = {"source": "simulation"}

    result = create_assessment_result(metadata=metadata)
    metadata["source"] = "external"

    assert result.metadata["source"] == "simulation"
    assert isinstance(result.metadata, MappingProxyType)


def test_risk_assessment_result_rejects_naive_datetime() -> None:
    """Reject timestamps without timezone information."""
    with pytest.raises(ValueError, match="timezone-aware"):
        create_assessment_result(
            created_at=datetime(2026, 1, 1),
        )


def test_risk_assessment_result_rejects_non_datetime_timestamp() -> None:
    """Reject timestamps that are not datetime objects."""
    with pytest.raises(TypeError):
        create_assessment_result(created_at="2026-01-01")


def test_risk_assessment_result_normalizes_timestamp_to_utc() -> None:
    """Convert timezone-aware timestamps to UTC."""
    timestamp = datetime(
        2026,
        1,
        1,
        9,
        0,
        tzinfo=timezone(timedelta(hours=2)),
    )

    result = create_assessment_result(created_at=timestamp)

    assert result.created_at == datetime(
        2026,
        1,
        1,
        7,
        0,
        tzinfo=timezone.utc,
    )


def test_risk_assessment_result_is_frozen() -> None:
    """Prevent modification of result model fields."""
    result = create_assessment_result()

    with pytest.raises(AttributeError):
        setattr(result, "summary", "Modified")


def test_risk_assessment_result_to_dict() -> None:
    """Serialize result fields into a dictionary."""
    risk_id = uuid4()
    assessment_id = uuid4()
    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)

    result = create_assessment_result(
        risk_id=risk_id,
        assessment_id=assessment_id,
        summary="Assessment completed.",
        status=RiskAssessmentStatus.COMPLETED,
        findings=[{"title": "Unauthorized Access"}],
        metadata={"source": "simulation"},
        created_at=timestamp,
    )

    serialized = result.to_dict()

    assert serialized == {
        "risk_id": str(risk_id),
        "assessment_id": str(assessment_id),
        "summary": "Assessment completed.",
        "status": "COMPLETED",
        "findings": [{"title": "Unauthorized Access"}],
        "metadata": {"source": "simulation"},
        "created_at": timestamp.isoformat(),
    }


def test_risk_assessment_result_from_dict() -> None:
    """Restore a result from dictionary data."""
    result = create_assessment_result(
        findings=[{"title": "Unauthorized Access"}],
        metadata={"source": "simulation"},
    )

    restored = RiskAssessmentResult.from_dict(result.to_dict())

    assert restored == result
    assert restored.findings == result.findings
    assert restored.metadata == result.metadata


def test_risk_assessment_result_json_round_trip() -> None:
    """Restore a result from its JSON representation."""
    result = create_assessment_result(
        summary="World security assessment completed.",
        findings=[
            {
                "title": "Unauthorized Access",
                "details": {"source": "simulation"},
            }
        ],
        metadata={"region": "World"},
    )

    serialized = result.to_json()
    restored = RiskAssessmentResult.from_json(serialized)

    assert restored == result
    assert RiskAssessmentResult.from_json(serialized).to_json() == serialized


def test_risk_assessment_result_rejects_incomplete_dict() -> None:
    """Reject serialized result data with missing fields."""
    data = create_assessment_result().to_dict()
    data.pop("summary")

    with pytest.raises(ValueError, match="missing or unexpected fields"):
        RiskAssessmentResult.from_dict(data)


def test_risk_assessment_result_rejects_unexpected_dict_fields() -> None:
    """Reject serialized result data with unexpected fields."""
    data = create_assessment_result().to_dict()
    data["unexpected"] = "value"

    with pytest.raises(ValueError, match="missing or unexpected fields"):
        RiskAssessmentResult.from_dict(data)


def test_risk_assessment_result_rejects_invalid_serialized_uuid() -> None:
    """Reject invalid UUID values in serialized result data."""
    data = create_assessment_result().to_dict()
    data["risk_id"] = "invalid-uuid"

    with pytest.raises(ValueError, match="valid UUID"):
        RiskAssessmentResult.from_dict(data)


def test_risk_assessment_result_rejects_invalid_serialized_status() -> None:
    """Reject unknown statuses in serialized result data."""
    data = create_assessment_result().to_dict()
    data["status"] = "UNKNOWN"

    with pytest.raises(ValueError, match="Invalid risk assessment status"):
        RiskAssessmentResult.from_dict(data)


def test_risk_assessment_result_rejects_invalid_serialized_datetime() -> None:
    """Reject invalid timestamps in serialized result data."""
    data = create_assessment_result().to_dict()
    data["created_at"] = "invalid-timestamp"

    with pytest.raises(ValueError, match="ISO 8601"):
        RiskAssessmentResult.from_dict(data)


def test_risk_assessment_result_rejects_unsupported_metadata_value() -> None:
    """Reject metadata values that cannot be serialized to JSON."""
    result = create_assessment_result(
        metadata={"identifier": uuid4()},
    )

    with pytest.raises(TypeError, match="Unsupported metadata value"):
        result.to_dict()


def test_risk_assessment_result_rejects_non_finite_finding_number() -> None:
    """Reject non-finite numbers in findings."""
    result = create_assessment_result(
        findings=[{"score": float("nan")}],
    )

    with pytest.raises(ValueError, match="Non-finite numbers"):
        result.to_dict()


def test_risk_assessment_result_rejects_invalid_json() -> None:
    """Reject malformed JSON input."""
    with pytest.raises(json.JSONDecodeError):
        RiskAssessmentResult.from_json("{invalid-json}")
