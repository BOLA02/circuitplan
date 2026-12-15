"""Domain exceptions.

A small, intentional exception hierarchy for the domain layer.  Only the
exceptions needed for this milestone are defined; speculative types are
deliberately omitted.
"""


class DomainError(Exception):
    """Base exception for all domain-layer errors.

    Catch this to handle any domain error regardless of specific subtype.
    """


class InvalidIdentifierError(DomainError):
    """Raised when an identifier is invalid or cannot be constructed.

    Used by :class:`~circuitplan_domain.shared.identifiers.DomainId` when
    the supplied value is not a valid UUID or is otherwise unacceptable.
    """


class InvalidProvenanceError(DomainError):
    """Raised when provenance data is invalid.

    Used by :class:`~circuitplan_domain.shared.provenance.Provenance` when
    required fields are missing or malformed.
    """
