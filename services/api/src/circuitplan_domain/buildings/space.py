"""Space entity.

Represents an enclosed space within a Floor of the Building aggregate
(see ``DOMAIN_ENTITY_CATALOGUE.md``).

Space is an immutable child entity with an independent :class:`DomainId``.
``area`` and ``clear_height`` are Pint Quantities.
``volume`` is derived from ``area × clear_height`` as a Pint Quantity in
cubic metres and is read-only.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isinf, isnan

import pint

from circuitplan_domain.buildings.floor import METER, Q_, ureg
from circuitplan_domain.shared.exceptions import DomainError
from circuitplan_domain.shared.identifiers import DomainId

SQUARE_METER = ureg.meter**2
CUBIC_METER = ureg.meter**3


def _validate_positive_area(value: object) -> pint.Quantity:
    """Validate that ``value`` is a positive area Quantity in square metres."""
    if not isinstance(value, pint.Quantity):
        raise DomainError(f"area must be a Pint Quantity, got {type(value).__name__}")
    if not value.check("[length]**2"):
        raise DomainError(f"area must have area dimensions, got {value.dimensionality}")
    magnitude = value.to(SQUARE_METER).magnitude
    if isnan(magnitude) or isinf(magnitude) or magnitude <= 0:
        raise DomainError("space area must be a positive finite area")
    return Q_(magnitude, SQUARE_METER)


def _validate_positive_length(value: object) -> pint.Quantity:
    """Validate that ``value`` is a positive length Quantity in metres."""
    if not isinstance(value, pint.Quantity):
        raise DomainError(
            f"clear_height must be a Pint Quantity, got {type(value).__name__}"
        )
    if not value.check("[length]"):
        raise DomainError(
            f"clear_height must have length dimensions, got {value.dimensionality}"
        )
    magnitude = value.to(METER).magnitude
    if isnan(magnitude) or isinf(magnitude) or magnitude <= 0:
        raise DomainError("space clear_height must be a positive finite length")
    return Q_(magnitude, METER)


@dataclass(frozen=True, eq=False)
class Space:
    """Space entity.

    Equality and hashing are based on ``id`` only: two Space instances
    referring to the same entity are equal even if other attributes
    differ.

    Attributes:
        id: Entity identity within the Building.
        floor_id: Identity of the owning Floor.
        name: User-visible space name.
        room_type: Space classification (e.g. bedroom, kitchen, living).
        area: Floor area as a Pint Quantity in square metres.
        clear_height: Internal clear height as a Pint Quantity in metres.
        volume: Derived volume as a Pint Quantity in cubic metres
            (area × clear_height), read-only.
    """

    id: DomainId
    floor_id: DomainId
    name: str
    room_type: str
    area: pint.Quantity
    clear_height: pint.Quantity

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise DomainError("space name must not be empty")
        if not self.room_type or not self.room_type.strip():
            raise DomainError("space room_type must not be empty")
        object.__setattr__(self, "area", _validate_positive_area(self.area))
        object.__setattr__(
            self, "clear_height", _validate_positive_length(self.clear_height)
        )

    @property
    def volume(self) -> pint.Quantity:
        """Derived volume in cubic metres (area × clear_height), read-only."""
        return Q_(
            self.area.to(SQUARE_METER).magnitude
            * self.clear_height.to(METER).magnitude,
            CUBIC_METER,
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Space):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    @classmethod
    def create(
        cls,
        *,
        floor_id: DomainId,
        name: str,
        room_type: str,
        area: pint.Quantity,
        clear_height: pint.Quantity,
        id: DomainId | None = None,
    ) -> Space:
        """Create a new :class:`Space`.

        Validates name, room_type, area, and clear_height.
        """
        return cls(
            id=id or DomainId.generate(),
            floor_id=floor_id,
            name=name.strip(),
            room_type=room_type.strip(),
            area=area,
            clear_height=clear_height,
        )
