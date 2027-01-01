"""Core data models for risk assessment."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Self, cast
from uuid import UUID, uuid4

from aapp_mart.risk.severity import classify_risk_severity
from aapp_mart.shared.constants import Severity
from aapp_mart.shared.validators import require_bounded_number, require_json_compatible


class RiskAssessmentStatus(StrEnum):
    """Represent the lifecycle states of a risk assessment."""

    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


def _validate_uuid(value: object, field_name: str) -> UUID:
    """Validate a UUID field."""
    if not isinstance(value, UUID):
        raise TypeError(f"{field_name} must be a UUID.")

    return value


def _validate_string(value: object, field_name: str) -> str:
    """Validate a non-empty string field."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string.")

    clean = value.strip()

    if not clean:
        raise ValueError(f"{field_name} must not be empty.")

    return clean


def _validate_description(value: object) -> str:
    """Validate a description field."""
    if not isinstance(value, str):
        raise TypeError("Risk description must be a string.")

    return value


def _validate_datetime(value: object, field_name: str) -> datetime:
    """Validate and normalize a timezone-aware datetime to UTC."""
    if not isinstance(value, datetime):
        raise TypeError(f"{field_name} must be a datetime.")

    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must be timezone-aware.")

    return value.astimezone(timezone.utc)


def _validate_metadata(value: object) -> Mapping[str, Any]:
    """Validate and protect metadata."""
    if not isinstance(value, Mapping):
        raise TypeError("Metadata must be a mapping.")

    items = cast(
        Iterable[tuple[object, Any]],
        value.items(),
    )

    metadata: dict[str, Any] = {}

    for key, item in items:
        if not isinstance(key, str):
            raise TypeError("Metadata keys must be strings.")

        metadata[key] = item

    return MappingProxyType(metadata)


def _empty_metadata() -> Mapping[str, Any]:
    """Create an empty metadata mapping."""
    return {}


def _empty_findings() -> tuple[Mapping[str, Any], ...]:
    """Create an empty findings collection."""
    return ()


def _validate_findings(
    value: object,
) -> tuple[Mapping[str, Any], ...]:
    """Validate and protect structured assessment findings."""
    if isinstance(value, (str, bytes)) or not isinstance(
        value,
        Iterable,
    ):
        raise TypeError("Findings must be an iterable of mappings.")

    items = cast(Iterable[object], value)
    findings: list[Mapping[str, Any]] = []

    for finding in items:
        if not isinstance(finding, Mapping):
            raise TypeError("Every finding must be a mapping.")

        raw_finding = cast(Mapping[object, Any], finding)
        normalized: dict[str, Any] = {}

        for key, item in raw_finding.items():
            if not isinstance(key, str):
                raise TypeError("Finding keys must be strings.")

            normalized[key] = item

        findings.append(MappingProxyType(normalized))

    return tuple(findings)


def _validate_status(value: object) -> RiskAssessmentStatus:
    """Validate a risk assessment status."""
    if not isinstance(value, RiskAssessmentStatus):
        raise TypeError("Assessment status must be a RiskAssessmentStatus.")

    return value


def _validate_payload(
    value: object,
    expected_keys: set[str],
    optional_keys: set[str] | None = None,
) -> Mapping[str, Any]:
    """Validate a serialized model payload."""
    if not isinstance(value, Mapping):
        raise TypeError("Serialized model data must be a mapping.")

    payload = cast(Mapping[object, Any], value)

    if any(not isinstance(key, str) for key in payload):
        raise TypeError("Serialized model keys must be strings.")

    keys = set(payload)
    allowed_keys = expected_keys | (optional_keys or set())

    if not expected_keys.issubset(keys) or not keys.issubset(allowed_keys):
        raise ValueError("Serialized model data contains missing or unexpected fields.")

    return cast(Mapping[str, Any], payload)


def _parse_uuid(value: object, field_name: str) -> UUID:
    """Parse a UUID from its serialized string representation."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string.")

    try:
        return UUID(value)
    except ValueError as exc:
        raise ValueError(f"{field_name} must contain a valid UUID.") from exc


def _parse_datetime(value: object, field_name: str) -> datetime:
    """Parse an ISO 8601 datetime string."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string.")

    try:
        timestamp = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a valid ISO 8601 timestamp.") from exc

    return _validate_datetime(timestamp, field_name)


def _parse_status(value: object) -> RiskAssessmentStatus:
    """Parse a risk assessment status from its serialized value."""
    if not isinstance(value, str):
        raise TypeError("Assessment status must be a string.")

    try:
        return RiskAssessmentStatus(value)
    except ValueError as exc:
        raise ValueError("Invalid risk assessment status.") from exc


def _serialize_json(value: Mapping[str, Any]) -> str:
    """Serialize a model payload into deterministic JSON."""
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


def _validate_score_component(
    value: object,
    field_name: str,
    minimum: float,
    maximum: float,
) -> float:
    """Validate a finite numeric risk score component."""
    return require_bounded_number(
        value,
        field_name,
        minimum,
        maximum,
    )


@dataclass(frozen=True, slots=True)
class RiskScore:
    """Represent a validated and deterministic risk score."""

    likelihood: float
    impact: float
    score: float

    def __post_init__(self) -> None:
        """Validate scoring components and their calculated result."""
        likelihood = _validate_score_component(
            self.likelihood,
            "Likelihood",
            0.0,
            1.0,
        )
        impact = _validate_score_component(
            self.impact,
            "Impact",
            0.0,
            10.0,
        )
        score = _validate_score_component(
            self.score,
            "Risk score",
            0.0,
            10.0,
        )

        expected_score = likelihood * impact

        if score != expected_score:
            raise ValueError("Risk score must equal likelihood multiplied by impact.")

        object.__setattr__(self, "likelihood", likelihood)
        object.__setattr__(self, "impact", impact)
        object.__setattr__(self, "score", score)

    def to_dict(self) -> dict[str, float]:
        """Return a dictionary representation of the risk score."""
        return {
            "likelihood": self.likelihood,
            "impact": self.impact,
            "score": self.score,
        }

    def to_json(self) -> str:
        """Serialize the risk score into deterministic JSON."""
        return _serialize_json(self.to_dict())

    @classmethod
    def from_dict(cls, value: object) -> Self:
        """Create a risk score from dictionary data."""
        payload = _validate_payload(
            value,
            {"likelihood", "impact", "score"},
        )

        return cls(
            likelihood=payload["likelihood"],
            impact=payload["impact"],
            score=payload["score"],
        )

    @classmethod
    def from_json(cls, value: str) -> Self:
        """Create a risk score from a JSON string."""
        return cls.from_dict(json.loads(value))


def _validate_risk_score(value: object) -> RiskScore | None:
    """Validate an optional risk score."""
    if value is None:
        return None

    if not isinstance(value, RiskScore):
        raise TypeError("Risk score must be a RiskScore instance.")

    return value


@dataclass(frozen=True, slots=True)
class Risk:
    """Represent a security risk."""

    risk_id: UUID = field(default_factory=uuid4)
    title: str = ""
    description: str = ""
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Mapping[str, Any] = field(default_factory=_empty_metadata)

    def __post_init__(self) -> None:
        """Validate and protect risk data."""
        object.__setattr__(
            self,
            "risk_id",
            _validate_uuid(self.risk_id, "Risk ID"),
        )
        object.__setattr__(
            self,
            "title",
            _validate_string(self.title, "Risk title"),
        )
        object.__setattr__(
            self,
            "description",
            _validate_description(self.description),
        )
        object.__setattr__(
            self,
            "created_at",
            _validate_datetime(
                self.created_at,
                "Creation timestamp",
            ),
        )
        object.__setattr__(
            self,
            "metadata",
            _validate_metadata(self.metadata),
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible representation of the risk."""
        return {
            "risk_id": str(self.risk_id),
            "title": self.title,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
            "metadata": require_json_compatible(
                self.metadata,
                "Non-finite numbers are not valid JSON values.",
                "Unsupported metadata value type: {}.",
            ),
        }

    def to_json(self) -> str:
        """Serialize the risk into deterministic JSON."""
        return _serialize_json(self.to_dict())

    @classmethod
    def from_dict(cls, value: object) -> Self:
        """Create a risk from serialized dictionary data."""
        payload = _validate_payload(
            value,
            {
                "risk_id",
                "title",
                "description",
                "created_at",
                "metadata",
            },
        )

        return cls(
            risk_id=_parse_uuid(payload["risk_id"], "Risk ID"),
            title=payload["title"],
            description=payload["description"],
            created_at=_parse_datetime(
                payload["created_at"],
                "Creation timestamp",
            ),
            metadata=payload["metadata"],
        )

    @classmethod
    def from_json(cls, value: str) -> Self:
        """Create a risk from a JSON string."""
        return cls.from_dict(json.loads(value))


@dataclass(frozen=True, slots=True)
class RiskAssessment:
    """Represent an assessment performed for a security risk."""

    risk_id: UUID
    assessment_id: UUID = field(default_factory=uuid4)
    status: RiskAssessmentStatus = RiskAssessmentStatus.PENDING
    assessed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Mapping[str, Any] = field(default_factory=_empty_metadata)

    def __post_init__(self) -> None:
        """Validate and protect risk assessment data."""
        object.__setattr__(
            self,
            "risk_id",
            _validate_uuid(self.risk_id, "Risk ID"),
        )
        object.__setattr__(
            self,
            "assessment_id",
            _validate_uuid(self.assessment_id, "Assessment ID"),
        )
        object.__setattr__(
            self,
            "status",
            _validate_status(self.status),
        )
        object.__setattr__(
            self,
            "assessed_at",
            _validate_datetime(
                self.assessed_at,
                "Assessment timestamp",
            ),
        )
        object.__setattr__(
            self,
            "metadata",
            _validate_metadata(self.metadata),
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible representation of the assessment."""
        return {
            "risk_id": str(self.risk_id),
            "assessment_id": str(self.assessment_id),
            "status": self.status.value,
            "assessed_at": self.assessed_at.isoformat(),
            "metadata": require_json_compatible(
                self.metadata,
                "Non-finite numbers are not valid JSON values.",
                "Unsupported metadata value type: {}.",
            ),
        }

    def to_json(self) -> str:
        """Serialize the assessment into deterministic JSON."""
        return _serialize_json(self.to_dict())

    @classmethod
    def from_dict(cls, value: object) -> Self:
        """Create an assessment from serialized dictionary data."""
        payload = _validate_payload(
            value,
            {
                "risk_id",
                "assessment_id",
                "status",
                "assessed_at",
                "metadata",
            },
        )

        return cls(
            risk_id=_parse_uuid(payload["risk_id"], "Risk ID"),
            assessment_id=_parse_uuid(
                payload["assessment_id"],
                "Assessment ID",
            ),
            status=_parse_status(payload["status"]),
            assessed_at=_parse_datetime(
                payload["assessed_at"],
                "Assessment timestamp",
            ),
            metadata=payload["metadata"],
        )

    @classmethod
    def from_json(cls, value: str) -> Self:
        """Create an assessment from serialized JSON."""
        return cls.from_dict(json.loads(value))


# pylint: disable=too-many-instance-attributes
@dataclass(frozen=True, slots=True)
class RiskAssessmentResult:
    """Represent the structured result of a risk assessment."""

    risk_id: UUID
    assessment_id: UUID
    summary: str
    status: RiskAssessmentStatus = RiskAssessmentStatus.COMPLETED
    findings: tuple[Mapping[str, Any], ...] = field(default_factory=_empty_findings)
    metadata: Mapping[str, Any] = field(default_factory=_empty_metadata)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    risk_score: RiskScore | None = None

    def __post_init__(self) -> None:
        """Validate and protect assessment result data."""
        object.__setattr__(
            self,
            "risk_id",
            _validate_uuid(self.risk_id, "Risk ID"),
        )
        object.__setattr__(
            self,
            "assessment_id",
            _validate_uuid(self.assessment_id, "Assessment ID"),
        )
        object.__setattr__(
            self,
            "summary",
            _validate_string(self.summary, "Assessment summary"),
        )
        object.__setattr__(
            self,
            "status",
            _validate_status(self.status),
        )
        object.__setattr__(
            self,
            "findings",
            _validate_findings(self.findings),
        )
        object.__setattr__(
            self,
            "metadata",
            _validate_metadata(self.metadata),
        )
        object.__setattr__(
            self,
            "created_at",
            _validate_datetime(
                self.created_at,
                "Result creation timestamp",
            ),
        )
        object.__setattr__(
            self,
            "risk_score",
            _validate_risk_score(self.risk_score),
        )

    @property
    def severity(self) -> Severity | None:
        """Return severity derived from the risk score, if available."""
        if self.risk_score is None:
            return None

        return classify_risk_severity(self.risk_score.score)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible representation of the result."""
        result: dict[str, Any] = {
            "risk_id": str(self.risk_id),
            "assessment_id": str(self.assessment_id),
            "summary": self.summary,
            "status": self.status.value,
            "findings": [
                require_json_compatible(
                    finding,
                    "Non-finite numbers are not valid JSON values.",
                    "Unsupported metadata value type: {}.",
                )
                for finding in self.findings
            ],
            "metadata": require_json_compatible(
                self.metadata,
                "Non-finite numbers are not valid JSON values.",
                "Unsupported metadata value type: {}.",
            ),
            "created_at": self.created_at.isoformat(),
        }

        if self.risk_score is not None:
            result["risk_score"] = self.risk_score.to_dict()

        return result

    def to_json(self) -> str:
        """Serialize the result into deterministic JSON."""
        return _serialize_json(self.to_dict())

    @classmethod
    def from_dict(cls, value: object) -> Self:
        """Create a result from serialized dictionary data."""
        payload = _validate_payload(
            value,
            {
                "risk_id",
                "assessment_id",
                "summary",
                "status",
                "findings",
                "metadata",
                "created_at",
            },
            optional_keys={"risk_score"},
        )

        risk_score_data = payload.get("risk_score")

        if risk_score_data is None:
            risk_score = None
        else:
            risk_score = RiskScore.from_dict(risk_score_data)

        return cls(
            risk_id=_parse_uuid(payload["risk_id"], "Risk ID"),
            assessment_id=_parse_uuid(
                payload["assessment_id"],
                "Assessment ID",
            ),
            summary=payload["summary"],
            status=_parse_status(payload["status"]),
            findings=payload["findings"],
            metadata=payload["metadata"],
            created_at=_parse_datetime(
                payload["created_at"],
                "Result creation timestamp",
            ),
            risk_score=risk_score,
        )

    @classmethod
    def from_json(cls, value: str) -> Self:
        """Create a result from serialized JSON."""
        return cls.from_dict(json.loads(value))


__all__ = (
    "Risk",
    "RiskAssessment",
    "RiskAssessmentResult",
    "RiskAssessmentStatus",
    "RiskScore",
)
