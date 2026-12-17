"""Project aggregate root.

Represents the workspace, ownership, and lifecycle boundary for a
CircuitPlan engineering project (see ``DOMAIN_ENTITY_CATALOGUE.md``).

Project is an aggregate root: external references point only to the root,
and child aggregates (Building, ElectricalInstallation, EnergySystem,
SimulationScenario) are referenced by ``(id, revision)`` only.  Project is
not the root of the entire engineering graph.

Tracked attributes (``id``, ``name``, ``owner_id``, ``created_at``,
``revised_at``, ``revision``, ``active_scenario_id``) cannot be assigned
directly after construction.  All state changes pass through the controlled
domain methods :meth:`revise` and :meth:`set_active_scenario`, which
guarantee revision tracking and validation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Self

from circuitplan_domain.shared.exceptions import DomainError
from circuitplan_domain.shared.identifiers import DomainId


@dataclass(eq=False)
class Project:
    """Project aggregate root.

    A mutable entity whose tracked attributes are protected from direct
    external assignment.  State changes must go through :meth:`revise` or
    :meth:`set_active_scenario`, both of which maintain revision integrity.

    Equality and hashing are based on ``id`` only: two Project instances
    referring to the same aggregate are equal even if other attributes
    differ.

    Attributes:
        id: Aggregate identity.
        name: User-visible project name (must be non-empty).
        owner_id: Owning user/workspace identity (auth deferred).
        created_at: Creation timestamp (UTC).
        revised_at: Last revision timestamp (UTC).
        revision: Optimistic concurrency version; increments on any
            aggregate-level change.
        active_scenario_id: Optional reference to the active
            :class:`SimulationScenario` by ID.
    """

    id: DomainId
    name: str
    owner_id: DomainId
    created_at: datetime
    revised_at: datetime
    revision: int
    active_scenario_id: DomainId | None = None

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
        if not self.name or not self.name.strip():
            raise DomainError("project name must not be empty")
        if self.revision < 0:
            raise DomainError("project revision must not be negative")
        object.__setattr__(self, "_frozen", True)

    @classmethod
    def create(
        cls,
        *,
        name: str,
        owner_id: DomainId,
        id: DomainId | None = None,
        active_scenario_id: DomainId | None = None,
    ) -> Self:
        """Create a new :class:`Project` in its initial state.

        Sets ``created_at`` and ``revised_at`` to the current UTC time and
        ``revision`` to 0.  Generates a new :class:`DomainId` when none is
        supplied.
        """
        now = datetime.now(tz=UTC)
        return cls(
            id=id or DomainId.generate(),
            name=name.strip(),
            owner_id=owner_id,
            created_at=now,
            revised_at=now,
            revision=0,
            active_scenario_id=active_scenario_id,
        )

    def revise(self) -> None:
        """Bump the revision and update ``revised_at``.

        Validates the current state before applying the change.  Increments
        ``revision`` exactly once and advances ``revised_at`` to the current
        UTC time.  If validation fails, the aggregate is left unchanged.

        Call this on any aggregate-level change so that cross-aggregate
        references preserve ``(id, revision)`` consistency.
        """
        if self.revision < 0:
            raise DomainError("project revision must not be negative")
        object.__setattr__(self, "revision", self.revision + 1)
        object.__setattr__(self, "revised_at", datetime.now(tz=UTC))

    def set_active_scenario(self, scenario_id: DomainId | None) -> None:
        """Switch the active scenario reference.

        Bumps the project revision when the referenced scenario changes.
        Passing ``None`` clears the active scenario.  Does not increment
        revision when the same scenario is already assigned.
        """
        if self.active_scenario_id != scenario_id:
            object.__setattr__(self, "active_scenario_id", scenario_id)
            self.revise()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Project):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
