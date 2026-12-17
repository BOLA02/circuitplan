"""Buildings domain module.

Provides the :class:`~circuitplan_domain.buildings.building.Building`
aggregate root and its :class:`~circuitplan_domain.buildings.floor.Floor`
and :class:`~circuitplan_domain.buildings.space.Space` child entities
(see ``DOMAIN_ENTITY_CATALOGUE.md``).
"""

from circuitplan_domain.buildings.building import Building
from circuitplan_domain.buildings.floor import Floor
from circuitplan_domain.buildings.space import Space

__all__ = ["Building", "Floor", "Space"]
