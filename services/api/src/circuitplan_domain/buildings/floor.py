"""Floor entity.

Represents one level of a Building within the Building aggregate
(see ``DOMAIN_ENTITY_CATALOGUE.md``).

Floor is an immutable child entity with an independent :class:`DomainId`.
Index 0 represents ground level; negative indices represent basements.
``height`` is a Pint Quantity in metres (floor-to-floor height).
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isinf, isnan

import pint

from circuitplan_domain.shared.exceptions import DomainError
from circuitplan_domain.shared.identifiers import DomainId

ureg = pint.UnitRegistry()
Q_ = ureg.Quantity

METER = ureg.meter


def _validate_positive_length(value: object) -> pint.Quantity:
    """Validate that ``value`` is a positive length Quantity in metres.

    Accepts any Pint Quantity with length dimensions and normalises it
    to metres.  Rejects non-Quantity inputs, incompatible dimensions,
    NaN, infinity, zero, and negative magnitudes.
    """
    if not isinstance(value, pint.Quantity):
        raise DomainError(f"height must be a Pint Quantity, got {type(value).__name__}")
    if not value.check("[length]"):
        raise DomainError(
            f"height must have length dimensions, got {value.dimensionality}"
        )
    magnitude = value.to(METER).magnitude
    if isnan(magnitude) or isinf(magnitude) or magnitude <= 0:
        raise DomainError("floor height must be a positive finite length")
    return Q_(magnitude, METER)


@dataclass(frozen=True, eq=False)
class Floor:
    """Floor entity.

    Equality and hashing are based on ``id`` only: two Floor instances
    referring to the same entity are equal even if other attributes
    differ.

    Attributes:
        id: Entity identity within the Building.
        building_id: Identity of the owning Building.
        index: Floor number (0 = ground, negative = basement).
        name: User-visible floor name.
        height: Floor-to-floor height as a Pint Quantity in metres.
    """

    id: DomainId
    building_id: DomainId
    index: int
    name: str
    height: pint.Quantity

    def __post_init__(self) -> None:
        if not isinstance(self.index, int) or isinstance(self.index, bool):
            raise DomainError("floor index must be an integer")
        if not self.name or not self.name.strip():
            raise DomainError("floor name must not be empty")
        object.__setattr__(self, "height", _validate_positive_length(self.height))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Floor):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    @classmethod
    def create(
        cls,
        *,
        building_id: DomainId,
        index: int,
        name: str,
        height: pint.Quantity,
        id: DomainId | None = None,
    ) -> Floor:
        """Create a new :class:`Floor`.

        Validates index, name, and height.
        """
        return cls(
            id=id or DomainId.generate(),
            building_id=building_id,
            index=index,
            name=name.strip(),
            height=height,
        )
