"""Sites domain module.

Provides the :class:`~circuitplan_domain.sites.site.Site` entity — the
geographic and climatic context for a CircuitPlan project (see
``DOMAIN_ENTITY_CATALOGUE.md``) — and the :class:`~circuitplan_domain.sites.site.LatLong`
value object.
"""

from circuitplan_domain.sites.site import LatLong, Site

__all__ = ["LatLong", "Site"]
