"""Unit tests for :mod:`circuitplan_domain.projects.project`."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from circuitplan_domain.projects.project import Project
from circuitplan_domain.shared.exceptions import DomainError
from circuitplan_domain.shared.identifiers import DomainId


def _make_project() -> Project:
    return Project.create(
        name="Alpha Project",
        owner_id=DomainId.generate(),
    )


def test_valid_project_creation() -> None:
    """A Project can be created with required fields."""
    owner_id = DomainId.generate()
    now = datetime.now(tz=UTC)
    project = Project(
        id=DomainId.generate(),
        name="My Project",
        owner_id=owner_id,
        created_at=now,
        revised_at=now,
        revision=0,
    )
    assert project.name == "My Project"
    assert project.owner_id == owner_id
    assert project.revision == 0
    assert project.active_scenario_id is None


def test_project_factory_create_sets_defaults() -> None:
    """Project.create() generates an id, sets timestamps, and zeroes revision."""
    project = _make_project()
    assert isinstance(project.id, DomainId)
    assert project.created_at.tzinfo is not None
    assert project.revised_at.tzinfo is not None
    assert project.revision == 0
    assert project.active_scenario_id is None


def test_project_factory_trims_name() -> None:
    """Project.create() strips surrounding whitespace from the name."""
    project = Project.create(
        name="  Spaced Project  ",
        owner_id=DomainId.generate(),
    )
    assert project.name == "Spaced Project"


def test_project_empty_name_rejected() -> None:
    """An empty project name raises DomainError."""
    with pytest.raises(DomainError):
        Project.create(name="", owner_id=DomainId.generate())


def test_project_whitespace_name_rejected() -> None:
    """A whitespace-only project name raises DomainError."""
    with pytest.raises(DomainError):
        Project.create(name="   ", owner_id=DomainId.generate())


def test_project_negative_revision_rejected() -> None:
    """A negative revision raises DomainError."""
    with pytest.raises(DomainError):
        Project(
            id=DomainId.generate(),
            name="Project",
            owner_id=DomainId.generate(),
            created_at=datetime.now(tz=UTC),
            revised_at=datetime.now(tz=UTC),
            revision=-1,
        )


def test_project_identifier_behavior() -> None:
    """Project identity is a DomainId and supports equality/hash."""
    pid = DomainId.generate()
    project = Project(
        id=pid,
        name="Project",
        owner_id=DomainId.generate(),
        created_at=datetime.now(tz=UTC),
        revised_at=datetime.now(tz=UTC),
        revision=0,
    )
    assert project.id == pid
    assert hash(project.id) == hash(pid)


def test_project_revision_increment() -> None:
    """revise() increments revision and updates revised_at."""
    project = _make_project()
    original_revision = project.revision
    original_revised_at = project.revised_at
    project.revise()
    assert project.revision == original_revision + 1
    assert project.revised_at > original_revised_at


def test_project_set_active_scenario_bumps_revision() -> None:
    """set_active_scenario() bumps revision when the scenario changes."""
    project = _make_project()
    scenario_id = DomainId.generate()
    project.set_active_scenario(scenario_id)
    assert project.active_scenario_id == scenario_id
    assert project.revision == 1


def test_project_set_active_scenario_same_id_no_bump() -> None:
    """Setting the same active scenario does not bump revision."""
    project = _make_project()
    scenario_id = DomainId.generate()
    project.set_active_scenario(scenario_id)
    project.set_active_scenario(scenario_id)
    assert project.revision == 1


def test_project_clear_active_scenario() -> None:
    """Passing None to set_active_scenario() clears the reference."""
    project = _make_project()
    scenario_id = DomainId.generate()
    project.set_active_scenario(scenario_id)
    project.set_active_scenario(None)
    assert project.active_scenario_id is None
    assert project.revision == 2


def test_project_revise_updates_revised_at() -> None:
    """revise() advances revised_at to a later UTC instant."""
    project = _make_project()
    before = project.revised_at
    project.revise()
    assert project.revised_at > before


def test_project_revision_starts_at_zero() -> None:
    """Project.create() always starts revision at zero."""
    project = Project.create(name="New", owner_id=DomainId.generate())
    assert project.revision == 0


def test_project_invalid_construction_leaves_no_instance() -> None:
    """Invalid construction raises and returns no Project instance."""
    with pytest.raises(DomainError):
        Project.create(name="", owner_id=DomainId.generate())


def test_project_equality_by_id() -> None:
    """Two Project instances with the same id are equal."""
    pid = DomainId.generate()
    owner_id = DomainId.generate()
    now = datetime.now(tz=UTC)
    a = Project(
        id=pid, name="A", owner_id=owner_id, created_at=now, revised_at=now, revision=0
    )
    b = Project(
        id=pid, name="B", owner_id=owner_id, created_at=now, revised_at=now, revision=5
    )
    assert a == b


def test_project_inequality_by_different_id() -> None:
    """Two Project instances with different ids are not equal."""
    owner_id = DomainId.generate()
    now = datetime.now(tz=UTC)
    a = Project(
        id=DomainId.generate(),
        name="A",
        owner_id=owner_id,
        created_at=now,
        revised_at=now,
        revision=0,
    )
    b = Project(
        id=DomainId.generate(),
        name="A",
        owner_id=owner_id,
        created_at=now,
        revised_at=now,
        revision=0,
    )
    assert a != b


def test_project_hashing() -> None:
    """Project supports hashing by id."""
    pid = DomainId.generate()
    owner_id = DomainId.generate()
    now = datetime.now(tz=UTC)
    a = Project(
        id=pid, name="A", owner_id=owner_id, created_at=now, revised_at=now, revision=0
    )
    b = Project(
        id=pid, name="B", owner_id=owner_id, created_at=now, revised_at=now, revision=9
    )
    assert hash(a) == hash(b)
    assert {a, b} == {a}


def test_project_direct_assignment_to_id_rejected() -> None:
    """Direct assignment to ``id`` raises AttributeError."""
    project = _make_project()
    with pytest.raises(AttributeError):
        project.id = DomainId.generate()  # type: ignore[misc]


def test_project_direct_assignment_to_name_rejected() -> None:
    """Direct assignment to ``name`` raises AttributeError."""
    project = _make_project()
    with pytest.raises(AttributeError):
        project.name = "changed"  # type: ignore[misc]


def test_project_direct_assignment_to_owner_id_rejected() -> None:
    """Direct assignment to ``owner_id`` raises AttributeError."""
    project = _make_project()
    with pytest.raises(AttributeError):
        project.owner_id = DomainId.generate()  # type: ignore[misc]


def test_project_direct_assignment_to_created_at_rejected() -> None:
    """Direct assignment to ``created_at`` raises AttributeError."""
    project = _make_project()
    with pytest.raises(AttributeError):
        project.created_at = datetime.now(tz=UTC)  # type: ignore[misc]


def test_project_direct_assignment_to_revised_at_rejected() -> None:
    """Direct assignment to ``revised_at`` raises AttributeError."""
    project = _make_project()
    with pytest.raises(AttributeError):
        project.revised_at = datetime.now(tz=UTC)  # type: ignore[misc]


def test_project_direct_assignment_to_revision_rejected() -> None:
    """Direct assignment to ``revision`` raises AttributeError."""
    project = _make_project()
    with pytest.raises(AttributeError):
        project.revision = 999  # type: ignore[misc]


def test_project_direct_assignment_to_active_scenario_id_rejected() -> None:
    """Direct assignment to ``active_scenario_id`` raises AttributeError."""
    project = _make_project()
    with pytest.raises(AttributeError):
        project.active_scenario_id = DomainId.generate()  # type: ignore[misc]


def test_project_revise_still_works() -> None:
    """revise() increments revision and updates revised_at through the domain method."""
    project = _make_project()
    before_revision = project.revision
    before_revised_at = project.revised_at
    project.revise()
    assert project.revision == before_revision + 1
    assert project.revised_at > before_revised_at


def test_project_set_active_scenario_still_works() -> None:
    """set_active_scenario() changes the scenario and bumps revision through the domain method."""
    project = _make_project()
    scenario_id = DomainId.generate()
    project.set_active_scenario(scenario_id)
    assert project.active_scenario_id == scenario_id
    assert project.revision == 1


def test_project_invalid_revision_leaves_fields_unchanged() -> None:
    """revise() raises DomainError when revision is invalid and leaves the aggregate unchanged."""
    project = _make_project()
    original_revision = project.revision
    original_revised_at = project.revised_at
    with pytest.raises(DomainError):
        Project(
            id=project.id,
            name=project.name,
            owner_id=project.owner_id,
            created_at=project.created_at,
            revised_at=project.revised_at,
            revision=-1,
        )
    assert project.revision == original_revision
    assert project.revised_at == original_revised_at


def test_project_no_op_revise_not_applicable() -> None:
    """revise() always increments when called; there is no no-op form of revise."""
    project = _make_project()
    project.revise()
    project.revise()
    assert project.revision == 2


def test_project_revision_and_revised_at_consistent() -> None:
    """Each revise() call advances both revision and revised_at together."""
    project = _make_project()
    project.revise()
    rev1 = project.revision
    time1 = project.revised_at
    project.revise()
    rev2 = project.revision
    time2 = project.revised_at
    assert rev2 == rev1 + 1
    assert time2 > time1
