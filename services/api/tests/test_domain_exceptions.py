"""Unit tests for :mod:`circuitplan_domain.shared.exceptions`."""

from circuitplan_domain.shared.exceptions import (
    DomainError,
    InvalidIdentifierError,
    InvalidProvenanceError,
)


def test_domain_error_base() -> None:
    """DomainError is the base of the domain exception hierarchy."""
    err = DomainError("boom")
    assert isinstance(err, Exception)
    assert str(err) == "boom"


def test_invalid_identifier_error_inherits_domain_error() -> None:
    """InvalidIdentifierError inherits from DomainError."""
    err = InvalidIdentifierError("bad id")
    assert isinstance(err, DomainError)
    assert isinstance(err, Exception)


def test_invalid_provenance_error_inherits_domain_error() -> None:
    """InvalidProvenanceError inherits from DomainError."""
    err = InvalidProvenanceError("bad provenance")
    assert isinstance(err, DomainError)
    assert isinstance(err, Exception)


def test_exception_types_are_distinct() -> None:
    """InvalidIdentifierError and InvalidProvenanceError are distinct types."""
    assert InvalidIdentifierError is not InvalidProvenanceError
    assert not issubclass(InvalidIdentifierError, InvalidProvenanceError)
    assert not issubclass(InvalidProvenanceError, InvalidIdentifierError)
