"""Projects domain module.

Provides the :class:`~circuitplan_domain.projects.project.Project` aggregate
root — the workspace, ownership, and lifecycle boundary for a CircuitPlan
engineering project (see ``DOMAIN_ENTITY_CATALOGUE.md``).
"""

from circuitplan_domain.projects.project import Project

__all__ = ["Project"]
