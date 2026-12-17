"""Site entity.

Represents the geographic and climatic context for a CircuitPlan project
(see ``DOMAIN_ENTITY_CATALOGUE.md``).

A Site is an entity, not an aggregate root: it is referenced by its owning
Project via ``project_id``.  The Phase 1 specification establishes a 1:1
Project-to-Site relationship for MVP, but that cardinality invariant is
enforced at the application layer, not by Site itself.  Site does not assume
that a project must permanently have exactly one site beyond the MVP scope.

Site is immutable (frozen): geographic context changes are modelled by
constructing a new Site rather than mutating an existing one, since no
controlled state-change methods are documented for Site in Phase 1.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Self

from circuitplan_domain.shared.exceptions import DomainError
from circuitplan_domain.shared.identifiers import DomainId

LATITUDE_MIN = -90.0
LATITUDE_MAX = 90.0
LONGITUDE_MIN = -180.0
LONGITUDE_MAX = 180.0


@dataclass(frozen=True)
class LatLong:
    """Immutable geographic coordinate pair.

    Latitude and longitude are expressed in decimal degrees.  This value
    object centralises range validation so that callers cannot construct an
    out-of-range coordinate or accidentally swap the two values.
    """

    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        if not LATITUDE_MIN <= self.latitude <= LATITUDE_MAX:
            raise DomainError(
                f"latitude {self.latitude} is outside valid range "
                f"[{LATITUDE_MIN}, {LATITUDE_MAX}]"
            )
        if not LONGITUDE_MIN <= self.longitude <= LONGITUDE_MAX:
            raise DomainError(
                f"longitude {self.longitude} is outside valid range "
                f"[{LONGITUDE_MIN}, {LONGITUDE_MAX}]"
            )


@dataclass(frozen=True, eq=False)
class Site:
    """Site entity.

    Represents the physical location associated with a project.

    Equality and hashing are based on ``id`` only: two Site instances
    referring to the same entity are equal even if other attributes
    differ.

    Attributes:
        id: Entity identity.
        project_id: Identity of the owning Project (1:1 for MVP).
        coordinates: Geographic location (latitude/longitude in degrees).
        address: Optional free-text address.
        climate_zone: Optional climatic zone designation.
        weather_dataset_id: Optional reference to an external
            :class:`WeatherDataset`.
    """

    id: DomainId
    project_id: DomainId
    coordinates: LatLong
    address: str | None = None
    climate_zone: str | None = None
    weather_dataset_id: DomainId | None = None

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Site):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    @classmethod
    def create(
        cls,
        *,
        project_id: DomainId,
        latitude: float,
        longitude: float,
        id: DomainId | None = None,
        address: str | None = None,
        climate_zone: str | None = None,
        weather_dataset_id: DomainId | None = None,
    ) -> Self:
        """Create a new :class:`Site`.

        Validates coordinate ranges via :class:`LatLong`.
        """
        return cls(
            id=id or DomainId.generate(),
            project_id=project_id,
            coordinates=LatLong(latitude=latitude, longitude=longitude),
            address=address,
            climate_zone=climate_zone,
            weather_dataset_id=weather_dataset_id,
        )
