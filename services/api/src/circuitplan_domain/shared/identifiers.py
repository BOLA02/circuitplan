"""Domain identifiers.

Provides an immutable, validated identifier value object used across all
domain modules. All CircuitPlan entity identities are UUIDs per the Phase 1
entity catalogue.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID, uuid4

from circuitplan_domain.shared.exceptions import InvalidIdentifierError


@dataclass(frozen=True)
class DomainId:
    """Immutable domain identifier wrapping a UUID.

    All CircuitPlan aggregate and entity identities use UUIDs (see
    ``DOMAIN_ENTITY_CATALOGUE.md``).  This value object centralises
    validation, immutability, equality, hashing, and string representation
    in one place rather than scattering ad-hoc UUID handling across modules.

    Design decision: a single ``DomainId`` class rather than a family of
    typed identifier subclasses (e.g. ``ProjectId``, ``BuildingId``).
    Rationale:

    * Every Phase 1 identity is a UUID; no entity-specific validation rules
      exist yet, so subclassing would add ceremony without benefit.
    * The instruction explicitly says not to introduce identifiers for every
      future entity yet.
    * A single class keeps the surface small while remaining type-safe: the
      wrapped ``uuid.UUID`` guarantees a valid identifier at all times.
    * If distinct identifier types become necessary later, ``DomainId`` can
      be subclassed without breaking existing code.
    """

    value: UUID

    def __post_init__(self) -> None:
        if not isinstance(self.value, UUID):
            raise InvalidIdentifierError(
                f"Identifier must be a UUID, got {type(self.value).__name__}"
            )

    @classmethod
    def generate(cls) -> DomainId:
        """Generate a new random ``DomainId`` (UUID4)."""
        return cls(value=uuid4())

    @classmethod
    def from_string(cls, value: str) -> DomainId:
        """Create a ``DomainId`` from its string representation.

        Raises:
            InvalidIdentifierError: if ``value`` is not a valid UUID string.
        """
        try:
            parsed = UUID(value)
        except (ValueError, AttributeError, TypeError) as exc:
            raise InvalidIdentifierError(
                f"Invalid identifier string: {value!r}"
            ) from exc
        return cls(value=parsed)

    def __str__(self) -> str:
        return str(self.value)

    def __repr__(self) -> str:
        return f"DomainId({self.value!r})"
