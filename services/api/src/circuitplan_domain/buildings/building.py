"""Building aggregate root.

Represents the spatial model of a building within a Project
(see ``DOMAIN_ENTITY_CATALOGUE.md``).

Building is an aggregate root: external references point only to the root,
and child entities (Floor, Space) are managed through controlled methods.
Building does not reference Site; both Building and Site are children of
Project (see ``DOMAIN_RELATIONSHIPS.md``).

Building controls all Floor and Space creation and removal.  Every
successful structural change increments ``revision`` exactly once and
updates ``revised_at``.  Failed operations leave the aggregate unchanged.

``storeys`` is derived from the Floor collection: it counts Floors with
``index >= 0`` (above-ground levels).  Basements (negative index) are not
counted as storeys.

Physical quantities use Pint :class:`~pint.Quantity` objects with
SI-based canonical units (metres for length, square metres for area,
cubic metres for volume), per ``UNITS_AND_MEASUREMENT_STANDARD.md``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Self

import pint

from circuitplan_domain.buildings.floor import Q_
from circuitplan_domain.shared.exceptions import DomainError
from circuitplan_domain.shared.identifiers import DomainId

if TYPE_CHECKING:
    from circuitplan_domain.buildings.floor import Floor
    from circuitplan_domain.buildings.space import Space


@dataclass(eq=False)
class Building:
    """Building aggregate root.

    A mutable entity whose tracked attributes are protected from direct
    external assignment.  State changes must go through the controlled
    aggregate methods (``add_floor``, ``remove_floor``, ``add_space``,
    ``remove_space``, ``revise``), all of which maintain revision integrity.

    Equality and hashing are based on ``id`` only: two Building instances
    referring to the same aggregate are equal even if other attributes
    differ.

    Attributes:
        id: Aggregate identity.
        project_id: Identity of the owning Project.
        revision: Optimistic concurrency version.
        created_at: Creation timestamp (UTC).
        revised_at: Last revision timestamp (UTC).
    """

    id: DomainId
    project_id: DomainId
    revision: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(tz=UTC))
    revised_at: datetime = field(default_factory=lambda: datetime.now(tz=UTC))

    _floors: list = field(default_factory=list, init=False, repr=False, compare=False)
    _spaces: list = field(default_factory=list, init=False, repr=False, compare=False)
    _frozen: bool = field(default=False, init=False, repr=False, compare=False)

    def __setattr__(self, name: str, value: object) -> None:
        if name == "_frozen":
            object.__setattr__(self, name, value)
            return
        if not getattr(self, "_frozen", False):
            object.__setattr__(self, name, value)
            return
        raise AttributeError(f"Cannot assign to '{name}' directly; use domain methods")

    def __post_init__(self) -> None:
        if self.revision < 0:
            raise DomainError("building revision must not be negative")
        object.__setattr__(self, "_frozen", True)

    @classmethod
    def create(
        cls,
        *,
        project_id: DomainId,
        id: DomainId | None = None,
    ) -> Self:
        """Create a new :class:`Building` in its initial state.

        Sets ``created_at`` and ``revised_at`` to the current UTC time and
        ``revision`` to 0.  Generates a new :class:`DomainId` when none is
        supplied.  No Floors exist initially, so ``storeys`` is 0.

        The resulting Building is structurally incomplete: it has no
        above-ground Floors.  Use :meth:`validate_structural_completeness`
        to check that a Building has at least one above-ground Floor before
        engineering assessment.
        """
        now = datetime.now(tz=UTC)
        return cls(
            id=id or DomainId.generate(),
            project_id=project_id,
            revision=0,
            created_at=now,
            revised_at=now,
        )

    @property
    def storeys(self) -> int:
        """Number of above-ground storeys (Floor index >= 0).

        Basements (negative index) are not counted as storeys.
        """
        return sum(1 for f in self._floors if f.index >= 0)

    @property
    def floors(self) -> tuple:
        """Return an immutable tuple of Floors in this Building."""
        return tuple(self._floors)

    @property
    def spaces(self) -> tuple:
        """Return an immutable tuple of Spaces in this Building."""
        return tuple(self._spaces)

    def validate_structural_completeness(self) -> None:
        """Validate that the Building is structurally complete.

        A structurally complete Building must have at least one
        above-ground Floor (index >= 0).

        Raises:
            DomainError: if the Building has zero above-ground Floors.
        """
        if self.storeys < 1:
            raise DomainError(
                "building must have at least one above-ground floor (storeys >= 1)"
            )

    def validate_mvp_eligibility(self) -> None:
        """Validate that the Building is eligible for the current MVP.

        The current MVP supports single-storey residential buildings.
        Exactly one above-ground Floor (index >= 0) is permitted.
        Basement Floors (negative index) are allowed but do not count
        toward above-ground storeys.

        Raises:
            DomainError: if the Building does not have exactly one
                above-ground Floor.
        """
        if self.storeys != 1:
            raise DomainError(
                "MVP requires exactly one above-ground floor "
                f"(storeys == 1, got {self.storeys})"
            )

    def revise(self) -> None:
        """Bump the revision and update ``revised_at``.

        Call this on any aggregate-level change so that cross-aggregate
        references preserve ``(id, revision)`` consistency.
        """
        if self.revision < 0:
            raise DomainError("building revision must not be negative")
        object.__setattr__(self, "revision", self.revision + 1)
        object.__setattr__(self, "revised_at", datetime.now(tz=UTC))

    def add_floor(
        self,
        *,
        index: int,
        name: str,
        height: pint.Quantity,
    ) -> Floor:
        """Add a :class:`Floor` to the Building.

        Floor index must be an integer and unique within the Building.
        Index 0 represents ground level; negative indices represent
        basements.  Height must be a positive Pint Quantity with length
        dimensions, normalised to metres.

        All validation is performed before any mutation.  If validation
        fails, the aggregate is left unchanged.

        Returns the created :class:`Floor`.
        """
        if not isinstance(index, int) or isinstance(index, bool):
            raise DomainError("floor index must be an integer")
        if not name or not name.strip():
            raise DomainError("floor name must not be empty")
        if not isinstance(height, pint.Quantity):
            raise DomainError(
                f"floor height must be a Pint Quantity, got {type(height).__name__}"
            )
        if not height.check("[length]"):
            raise DomainError(
                f"floor height must have length dimensions, got {height.dimensionality}"
            )
        height_m = height.to("meter").magnitude
        from math import isinf, isnan

        if isnan(height_m) or isinf(height_m) or height_m <= 0:
            raise DomainError("floor height must be a positive finite length")
        if any(f.index == index for f in self._floors):
            raise DomainError(f"floor index {index} already exists in this building")

        from circuitplan_domain.buildings.floor import Floor

        # Validate that the generated Floor ID does not collide with existing IDs.
        new_id = DomainId.generate()
        if any(f.id == new_id for f in self._floors):
            raise DomainError("generated floor ID collides with existing floor")

        floor = Floor(
            id=new_id,
            building_id=self.id,
            index=index,
            name=name.strip(),
            height=Q_(height_m, "meter"),
        )
        new_floors = [*self._floors, floor]
        object.__setattr__(self, "_floors", new_floors)
        self.revise()
        return floor

    def remove_floor(
        self,
        *,
        floor_id: DomainId,
        cascade: bool = False,
    ) -> None:
        """Remove a :class:`Floor` from the Building.

        By default, removal is rejected if the Floor contains Spaces.
        Pass ``cascade=True`` to remove the Floor and all its Spaces.

        All validation and state computation is performed before any
        mutation.  If validation fails, the aggregate is left unchanged.
        Cascade removal is atomic: Floor and its Spaces are removed
        together, then revision is incremented once.

        Raises:
            DomainError: if the Floor is not found, or if it contains
                Spaces and ``cascade`` is ``False``.
        """
        floor = next((f for f in self._floors if f.id == floor_id), None)
        if floor is None:
            raise DomainError(f"floor {floor_id} not found in this building")

        floor_spaces = [s for s in self._spaces if s.floor_id == floor_id]
        if floor_spaces and not cascade:
            raise DomainError(
                f"floor {floor_id} contains {len(floor_spaces)} space(s); "
                "use cascade=True to remove"
            )

        new_floors = [f for f in self._floors if f.id != floor_id]
        object.__setattr__(self, "_floors", new_floors)

        if cascade:
            new_spaces = [s for s in self._spaces if s.floor_id != floor_id]
            object.__setattr__(self, "_spaces", new_spaces)

        self.revise()

    def add_space(
        self,
        *,
        floor_id: DomainId,
        name: str,
        room_type: str,
        area: pint.Quantity,
        clear_height: pint.Quantity,
    ) -> Space:
        """Add a :class:`Space` to a Floor in the Building.

        The Floor must exist in this Building.  Area must be a positive
        Pint Quantity with area dimensions, normalised to square metres.
        Clear height must be a positive Pint Quantity with length
        dimensions, normalised to metres.

        All validation is performed before any mutation.  If validation
        fails, the aggregate is left unchanged.

        Returns the created :class:`Space`.
        """
        if not any(f.id == floor_id for f in self._floors):
            raise DomainError(f"floor {floor_id} not found in this building")
        if not name or not name.strip():
            raise DomainError("space name must not be empty")
        if not room_type or not room_type.strip():
            raise DomainError("space room_type must not be empty")
        if not isinstance(area, pint.Quantity):
            raise DomainError(
                f"space area must be a Pint Quantity, got {type(area).__name__}"
            )
        if not area.check("[length]**2"):
            raise DomainError(
                f"space area must have area dimensions, got {area.dimensionality}"
            )
        area_m2 = area.to("meter**2").magnitude
        from math import isinf, isnan

        if isnan(area_m2) or isinf(area_m2) or area_m2 <= 0:
            raise DomainError("space area must be a positive finite area")
        if not isinstance(clear_height, pint.Quantity):
            raise DomainError(
                f"space clear_height must be a Pint Quantity, got {type(clear_height).__name__}"
            )
        if not clear_height.check("[length]"):
            raise DomainError(
                f"space clear_height must have length dimensions, got {clear_height.dimensionality}"
            )
        clear_height_m = clear_height.to("meter").magnitude
        if isnan(clear_height_m) or isinf(clear_height_m) or clear_height_m <= 0:
            raise DomainError("space clear_height must be a positive finite length")

        from circuitplan_domain.buildings.space import Space

        # Validate that the generated Space ID does not collide with existing IDs.
        new_id = DomainId.generate()
        if any(s.id == new_id for s in self._spaces):
            raise DomainError("generated space ID collides with existing space")

        space = Space(
            id=new_id,
            floor_id=floor_id,
            name=name.strip(),
            room_type=room_type.strip(),
            area=Q_(area_m2, "meter**2"),
            clear_height=Q_(clear_height_m, "meter"),
        )
        new_spaces = [*self._spaces, space]
        object.__setattr__(self, "_spaces", new_spaces)
        self.revise()
        return space

    def remove_space(self, *, space_id: DomainId) -> None:
        """Remove a :class:`Space` from the Building.

        Raises:
            DomainError: if the Space is not found.
        """
        if not any(s.id == space_id for s in self._spaces):
            raise DomainError(f"space {space_id} not found in this building")

        new_spaces = [s for s in self._spaces if s.id != space_id]
        object.__setattr__(self, "_spaces", new_spaces)
        self.revise()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Building):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
