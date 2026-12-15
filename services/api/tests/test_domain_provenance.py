"""Unit tests for :mod:`circuitplan_domain.shared.provenance`."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from circuitplan_domain.shared.exceptions import InvalidProvenanceError
from circuitplan_domain.shared.provenance import (
    Provenance,
    SourceType,
    VerificationStatus,
)


def test_source_type_values() -> None:
    """SourceType defines the Phase 1 approved source categories."""
    assert SourceType.MEASURED.value == "measured"
    assert SourceType.MANUFACTURER_SPEC.value == "manufacturer_spec"
    assert SourceType.USER_SPECIFIED.value == "user_specified"
    assert SourceType.ASSUMPTION.value == "assumption"
    assert SourceType.ESTIMATE.value == "estimate"


def test_verification_status_values() -> None:
    """VerificationStatus defines independent review categories."""
    assert VerificationStatus.UNVERIFIED.value == "unverified"
    assert VerificationStatus.REVIEWER_APPROVED.value == "reviewer_approved"
    assert VerificationStatus.SITE_VERIFIED.value == "site_verified"


def test_provenance_creation() -> None:
    """Provenance can be created with all fields."""
    now = datetime.now(tz=UTC)
    p = Provenance(
        source_type=SourceType.MEASURED,
        source_ref="datasheet-42",
        recorded_at=now,
        unit="W",
        verification_status=VerificationStatus.REVIEWER_APPROVED,
        assumption_flag=False,
    )
    assert p.source_type == SourceType.MEASURED
    assert p.source_ref == "datasheet-42"
    assert p.recorded_at == now
    assert p.unit == "W"
    assert p.verification_status == VerificationStatus.REVIEWER_APPROVED
    assert p.assumption_flag is False


def test_provenance_defaults() -> None:
    """Provenance defaults verification_status to UNVERIFIED and assumption_flag to False."""
    now = datetime.now(tz=UTC)
    p = Provenance(
        source_type=SourceType.ESTIMATE,
        source_ref="calc-1",
        recorded_at=now,
        unit="kWh",
    )
    assert p.verification_status == VerificationStatus.UNVERIFIED
    assert p.assumption_flag is False


def test_provenance_immutable() -> None:
    """Provenance is frozen; attribute assignment raises."""
    now = datetime.now(tz=UTC)
    p = Provenance(
        source_type=SourceType.ASSUMPTION,
        source_ref="ref",
        recorded_at=now,
        unit="m2",
    )
    with pytest.raises(AttributeError):
        p.source_ref = "changed"  # type: ignore[misc]


def test_provenance_rejects_empty_source_ref() -> None:
    """Provenance rejects empty source_ref."""
    now = datetime.now(tz=UTC)
    with pytest.raises(InvalidProvenanceError):
        Provenance(
            source_type=SourceType.MEASURED,
            source_ref="",
            recorded_at=now,
            unit="W",
        )


def test_provenance_rejects_empty_unit() -> None:
    """Provenance rejects empty unit."""
    now = datetime.now(tz=UTC)
    with pytest.raises(InvalidProvenanceError):
        Provenance(
            source_type=SourceType.MEASURED,
            source_ref="ref",
            recorded_at=now,
            unit="",
        )


def test_provenance_source_and_verification_are_independent() -> None:
    """SourceType and VerificationStatus are orthogonal concepts."""
    now = datetime.now(tz=UTC)
    p = Provenance(
        source_type=SourceType.MANUFACTURER_SPEC,
        source_ref="ds-1",
        recorded_at=now,
        unit="V",
        verification_status=VerificationStatus.SITE_VERIFIED,
    )
    assert p.source_type == SourceType.MANUFACTURER_SPEC
    assert p.verification_status == VerificationStatus.SITE_VERIFIED


def test_provenance_create_factory() -> None:
    """Provenance.create() is a convenience factory."""
    p = Provenance.create(
        source_type=SourceType.ESTIMATE,
        source_ref="calc-7",
        unit="kW",
    )
    assert p.source_type == SourceType.ESTIMATE
    assert p.source_ref == "calc-7"
    assert p.unit == "kW"
    assert p.verification_status == VerificationStatus.UNVERIFIED
    assert p.recorded_at.tzinfo is not None


def test_provenance_assumption_flag_independent_of_source_type() -> None:
    """assumption_flag is not redundant with SourceType.ASSUMPTION per Phase 1.

    A value can be source_type=assumption with assumption_flag=True, but the
    flag can also be set independently (e.g. ESTIMATE + assumption_flag=True
    would be unusual but is not contradictory).
    """
    now = datetime.now(tz=UTC)
    p = Provenance(
        source_type=SourceType.ESTIMATE,
        source_ref="calc-1",
        recorded_at=now,
        unit="kW",
        assumption_flag=True,
    )
    assert p.source_type == SourceType.ESTIMATE
    assert p.assumption_flag is True


def test_provenance_reviewer_approved_not_site_verified() -> None:
    """reviewer_approved and site_verified are distinct VerificationStatus values.

    Professional approval does not automatically imply site verification.
    """
    now = datetime.now(tz=UTC)
    p = Provenance(
        source_type=SourceType.MANUFACTURER_SPEC,
        source_ref="ds-1",
        recorded_at=now,
        unit="V",
        verification_status=VerificationStatus.REVIEWER_APPROVED,
    )
    assert p.verification_status == VerificationStatus.REVIEWER_APPROVED
    assert p.verification_status != VerificationStatus.SITE_VERIFIED


def test_provenance_verified_is_not_a_source_type() -> None:
    """'verified' is intentionally not a SourceType member (Phase 1 decision A13)."""
    with pytest.raises(ValueError):
        SourceType("verified")  # type: ignore[arg-type]


def test_provenance_naive_datetime_gets_utc_without_wall_clock_change() -> None:
    """A naive datetime is marked UTC without altering the wall-clock instant."""
    naive = datetime(2024, 1, 15, 12, 30, 0)
    p = Provenance(
        source_type=SourceType.MEASURED,
        source_ref="log-9",
        recorded_at=naive,
        unit="W",
    )
    assert p.recorded_at.tzinfo == UTC
    assert p.recorded_at.hour == 12
    assert p.recorded_at.minute == 30
    assert p.recorded_at.second == 0
