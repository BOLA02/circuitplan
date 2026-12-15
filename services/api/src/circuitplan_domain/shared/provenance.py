"""Provenance value object.

Represents the provenance categories approved in Phase 1
(see ``DATA_PROVENANCE_AND_VERSIONING.md``).

The Phase 1 specification deliberately separates two concepts that are often
collapsed:

* ``source_type`` — where a value came from (measured, manufacturer_spec,
  user_specified, assumption, estimate).
* ``verification_status`` — independent verification of the value
  (unverified, reviewer_approved, site_verified).

These are orthogonal: a ``manufacturer_spec`` value may be ``unverified``
or ``site_verified``; a ``user_specified`` value may be ``reviewer_approved``.
This implementation preserves that distinction rather than merging them into
a single enum.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import Enum

from circuitplan_domain.shared.exceptions import InvalidProvenanceError


class SourceType(str, Enum):
    """Where an engineering value originated.

    ``verified`` is intentionally *not* a source type; verification is
    captured separately via :class:`VerificationStatus`.
    """

    MEASURED = "measured"
    MANUFACTURER_SPEC = "manufacturer_spec"
    USER_SPECIFIED = "user_specified"
    ASSUMPTION = "assumption"
    ESTIMATE = "estimate"


class VerificationStatus(str, Enum):
    """Independent verification status of a value.

    Orthogonal to :class:`SourceType`; a value's source and its
    verification are independent attributes per Phase 1.
    """

    UNVERIFIED = "unverified"
    REVIEWER_APPROVED = "reviewer_approved"
    SITE_VERIFIED = "site_verified"


@dataclass(frozen=True)
class Provenance:
    """Immutable provenance record for an engineering input.

    Attributes:
        source_type: Where the value came from.
        source_ref: Human-readable reference (datasheet, invoice, etc.).
        recorded_at: When the value was recorded (UTC).
        unit: Unit of the value (see ``UNITS_AND_MEASUREMENT_STANDARD.md``).
        verification_status: Independent verification status; defaults to
            ``UNVERIFIED``.
        assumption_flag: True for provisional/reference-scenario values.
    """

    source_type: SourceType
    source_ref: str
    recorded_at: datetime
    unit: str
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    assumption_flag: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.source_type, SourceType):
            raise InvalidProvenanceError(
                f"source_type must be a SourceType, got {type(self.source_type).__name__}"
            )
        if not self.source_ref or not self.source_ref.strip():
            raise InvalidProvenanceError("source_ref must not be empty")
        if not self.unit or not self.unit.strip():
            raise InvalidProvenanceError("unit must not be empty")
        if not isinstance(self.recorded_at, datetime):
            raise InvalidProvenanceError(
                f"recorded_at must be a datetime, got {type(self.recorded_at).__name__}"
            )
        # Normalise to UTC if no timezone info is present.
        if self.recorded_at.tzinfo is None:
            object.__setattr__(
                self,
                "recorded_at",
                self.recorded_at.replace(tzinfo=UTC),
            )

    @classmethod
    def create(
        cls,
        source_type: SourceType,
        source_ref: str,
        unit: str,
        *,
        verification_status: VerificationStatus = VerificationStatus.UNVERIFIED,
        assumption_flag: bool = False,
        recorded_at: datetime | None = None,
    ) -> Provenance:
        """Factory convenience for constructing a :class:`Provenance`.

        ``recorded_at`` defaults to the current UTC time.
        """
        if recorded_at is None:
            recorded_at = datetime.now(tz=UTC)
        return cls(
            source_type=source_type,
            source_ref=source_ref,
            recorded_at=recorded_at,
            unit=unit,
            verification_status=verification_status,
            assumption_flag=assumption_flag,
        )
