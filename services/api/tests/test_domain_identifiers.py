"""Unit tests for :mod:`circuitplan_domain.shared.identifiers`."""

from __future__ import annotations

import uuid

import pytest

from circuitplan_domain.shared.exceptions import InvalidIdentifierError
from circuitplan_domain.shared.identifiers import DomainId


def test_domain_id_creation_from_uuid() -> None:
    """A DomainId can be created from a uuid.UUID value."""
    uid = uuid.uuid4()
    did = DomainId(value=uid)
    assert did.value == uid


def test_domain_id_generate() -> None:
    """DomainId.generate() produces a valid UUID4 identifier."""
    did = DomainId.generate()
    assert isinstance(did.value, uuid.UUID)
    assert did.value.version == 4


def test_domain_id_from_string() -> None:
    """DomainId.from_string() parses a valid UUID string."""
    expected = uuid.uuid4()
    did = DomainId.from_string(str(expected))
    assert did.value == expected


def test_domain_id_from_string_invalid() -> None:
    """DomainId.from_string() rejects non-UUID strings."""
    with pytest.raises(InvalidIdentifierError):
        DomainId.from_string("not-a-uuid")
    with pytest.raises(InvalidIdentifierError):
        DomainId.from_string("")
    with pytest.raises(InvalidIdentifierError):
        DomainId.from_string("12345")


def test_domain_id_immutable() -> None:
    """DomainId is frozen; attribute assignment raises."""
    did = DomainId.generate()
    with pytest.raises(AttributeError):
        did.value = uuid.uuid4()  # type: ignore[misc]


def test_domain_id_equality() -> None:
    """DomainId supports equality comparison by wrapped UUID value."""
    uid = uuid.uuid4()
    assert DomainId(value=uid) == DomainId(value=uid)
    assert DomainId(value=uid) != DomainId(value=uuid.uuid4())


def test_domain_id_hashing() -> None:
    """DomainId supports hashing and can be used in sets/dicts."""
    uid = uuid.uuid4()
    did_a = DomainId(value=uid)
    did_b = DomainId(value=uid)
    assert hash(did_a) == hash(did_b)
    assert {did_a, did_b} == {did_a}


def test_domain_id_string_representation() -> None:
    """DomainId has a clear string representation."""
    uid = uuid.uuid4()
    did = DomainId(value=uid)
    assert str(did) == str(uid)
    assert "DomainId" in repr(did)


def test_domain_id_rejects_none() -> None:
    """DomainId rejects None as a value."""
    with pytest.raises(InvalidIdentifierError):
        DomainId(value=None)  # type: ignore[arg-type]


def test_domain_id_rejects_non_uuid_types() -> None:
    """DomainId rejects non-UUID types such as int and str."""
    with pytest.raises(InvalidIdentifierError):
        DomainId(value=12345)  # type: ignore[arg-type]
    with pytest.raises(InvalidIdentifierError):
        DomainId(value="not-a-uuid")  # type: ignore[arg-type]


def test_domain_id_from_string_case_insensitive() -> None:
    """UUID strings are case-insensitive per the UUID standard."""
    uid = uuid.uuid4()
    upper = str(uid).upper()
    did = DomainId.from_string(upper)
    assert did.value == uid


def test_domain_id_from_string_equals_direct_construction() -> None:
    """A DomainId from a string equals one built directly from the UUID."""
    uid = uuid.uuid4()
    assert DomainId.from_string(str(uid)) == DomainId(value=uid)
