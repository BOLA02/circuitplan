"""Unit tests for :mod:`circuitplan_domain.buildings.building`."""

from __future__ import annotations

from datetime import UTC, datetime

import pint
import pytest

from circuitplan_domain.buildings.building import Building
from circuitplan_domain.buildings.floor import Floor
from circuitplan_domain.buildings.space import Space
from circuitplan_domain.shared.exceptions import DomainError
from circuitplan_domain.shared.identifiers import DomainId

Q_ = pint.UnitRegistry().Quantity


def _make_building() -> Building:
    return Building.create(project_id=DomainId.generate())


def test_valid_building_creation() -> None:
    """A Building can be created with required fields."""
    project_id = DomainId.generate()
    now = datetime.now(tz=UTC)
    building = Building(
        id=DomainId.generate(),
        project_id=project_id,
        revision=0,
        created_at=now,
        revised_at=now,
    )
    assert building.project_id == project_id
    assert building.storeys == 0
    assert building.revision == 0


def test_building_factory_create_sets_defaults() -> None:
    """Building.create() generates an id, sets timestamps, and zeroes revision."""
    project_id = DomainId.generate()
    building = Building.create(project_id=project_id)
    assert isinstance(building.id, DomainId)
    assert building.project_id == project_id
    assert building.storeys == 0
    assert building.revision == 0
    assert building.created_at.tzinfo is not None
    assert building.revised_at.tzinfo is not None


def test_building_revise_increments_revision() -> None:
    """revise() increments revision exactly once."""
    building = _make_building()
    original = building.revision
    building.revise()
    assert building.revision == original + 1


def test_building_revise_updates_revised_at() -> None:
    """revise() advances revised_at to a later UTC instant."""
    building = _make_building()
    before = building.revised_at
    building.revise()
    assert building.revised_at > before


def test_building_add_floor_valid() -> None:
    """add_floor() adds a Floor and storeys reflects above-ground count."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    assert floor.index == 0
    assert floor.name == "Ground"
    assert floor.height.magnitude == 3.0
    assert building.storeys == 1
    assert building.revision == 1


def test_building_add_floor_above_ground_increments_storeys() -> None:
    """Adding floors with index >= 0 increases storeys."""
    building = _make_building()
    building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.add_floor(index=1, name="First", height=Q_(3.0, "meter"))
    assert building.storeys == 2


def test_building_add_floor_basement_does_not_increment_storeys() -> None:
    """Adding a basement floor (index < 0) does not increase storeys."""
    building = _make_building()
    building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.add_floor(index=-1, name="Basement", height=Q_(3.0, "meter"))
    assert building.storeys == 1


def test_building_add_floor_duplicate_index_rejected() -> None:
    """add_floor() rejects duplicate floor indices."""
    building = _make_building()
    building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    with pytest.raises(DomainError):
        building.add_floor(index=0, name="Ground Again", height=Q_(3.0, "meter"))


def test_building_add_floor_non_integer_index_rejected() -> None:
    """add_floor() rejects non-integer indices."""
    building = _make_building()
    with pytest.raises(DomainError):
        building.add_floor(index=0.5, name="Bad", height=Q_(3.0, "meter"))  # type: ignore[arg-type]


def test_building_add_floor_empty_name_rejected() -> None:
    """add_floor() rejects empty floor names."""
    building = _make_building()
    with pytest.raises(DomainError):
        building.add_floor(index=0, name="", height=Q_(3.0, "meter"))


def test_building_add_floor_non_quantity_height_rejected() -> None:
    """add_floor() rejects non-Pint-Quantity height values."""
    building = _make_building()
    with pytest.raises(DomainError):
        building.add_floor(index=0, name="Ground", height=3.0)  # type: ignore[arg-type]


def test_building_add_floor_incompatible_dimension_height_rejected() -> None:
    """add_floor() rejects height quantities with non-length dimensions."""
    building = _make_building()
    with pytest.raises(DomainError):
        building.add_floor(index=0, name="Ground", height=Q_(3.0, "second"))


def test_building_add_floor_non_positive_height_rejected() -> None:
    """add_floor() rejects non-positive heights."""
    building = _make_building()
    with pytest.raises(DomainError):
        building.add_floor(index=0, name="Ground", height=Q_(0.0, "meter"))
    with pytest.raises(DomainError):
        building.add_floor(index=0, name="Ground", height=Q_(-1.0, "meter"))


def test_building_add_floor_height_equivalent_units() -> None:
    """add_floor() accepts equivalent length units and normalises to metres."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(300.0, "centimeter"))
    assert floor.height.magnitude == 3.0
    assert floor.height.units == "meter"


def test_building_add_space_valid() -> None:
    """add_space() adds a Space and increments revision."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    space = building.add_space(
        floor_id=floor.id,
        name="Kitchen",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    assert space.floor_id == floor.id
    assert space.name == "Kitchen"
    assert space.room_type == "kitchen"
    assert space.area.magnitude == 12.0
    assert space.clear_height.magnitude == 2.5
    assert space.volume.magnitude == 30.0
    assert building.revision == 2


def test_building_add_space_invalid_floor_rejected() -> None:
    """add_space() rejects a floor_id not in this Building."""
    building = _make_building()
    with pytest.raises(DomainError):
        building.add_space(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )


def test_building_add_space_empty_name_rejected() -> None:
    """add_space() rejects empty space names."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    with pytest.raises(DomainError):
        building.add_space(
            floor_id=floor.id,
            name="",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )


def test_building_add_space_empty_room_type_rejected() -> None:
    """add_space() rejects empty room types."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    with pytest.raises(DomainError):
        building.add_space(
            floor_id=floor.id,
            name="Kitchen",
            room_type="",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )


def test_building_add_space_non_quantity_area_rejected() -> None:
    """add_space() rejects non-Pint-Quantity area values."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    with pytest.raises(DomainError):
        building.add_space(
            floor_id=floor.id,
            name="Kitchen",
            room_type="kitchen",
            area=12.0,  # type: ignore[arg-type]
            clear_height=Q_(2.5, "meter"),
        )


def test_building_add_space_non_quantity_clear_height_rejected() -> None:
    """add_space() rejects non-Pint-Quantity clear_height values."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    with pytest.raises(DomainError):
        building.add_space(
            floor_id=floor.id,
            name="Kitchen",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=2.5,  # type: ignore[arg-type]
        )


def test_building_add_space_non_positive_area_rejected() -> None:
    """add_space() rejects non-positive area."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    with pytest.raises(DomainError):
        building.add_space(
            floor_id=floor.id,
            name="Kitchen",
            room_type="kitchen",
            area=Q_(0.0, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )


def test_building_add_space_non_positive_clear_height_rejected() -> None:
    """add_space() rejects non-positive clear_height."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    with pytest.raises(DomainError):
        building.add_space(
            floor_id=floor.id,
            name="Kitchen",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(0.0, "meter"),
        )


def test_building_add_space_area_equivalent_units() -> None:
    """add_space() accepts equivalent area units and normalises to square metres."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    space = building.add_space(
        floor_id=floor.id,
        name="Kitchen",
        room_type="kitchen",
        area=Q_(120000.0, "centimeter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    assert abs(space.area.magnitude - 12.0) < 0.001
    assert space.area.units == "meter**2"


def test_building_remove_space_valid() -> None:
    """remove_space() removes a Space and increments revision."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    space = building.add_space(
        floor_id=floor.id,
        name="Kitchen",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    building.remove_space(space_id=space.id)
    assert len(building.spaces) == 0
    assert building.revision == 3


def test_building_remove_space_invalid_id_rejected() -> None:
    """remove_space() rejects unknown space ids."""
    building = _make_building()
    with pytest.raises(DomainError):
        building.remove_space(space_id=DomainId.generate())


def test_building_remove_floor_without_spaces() -> None:
    """remove_floor() removes a Floor that has no Spaces."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.remove_floor(floor_id=floor.id)
    assert len(building.floors) == 0
    assert building.storeys == 0


def test_building_remove_floor_with_spaces_rejected() -> None:
    """remove_floor() rejects a Floor that contains Spaces unless cascade=True."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.add_space(
        floor_id=floor.id,
        name="Kitchen",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    with pytest.raises(DomainError):
        building.remove_floor(floor_id=floor.id)
    assert len(building.floors) == 1
    assert len(building.spaces) == 1


def test_building_remove_floor_with_cascade() -> None:
    """remove_floor(cascade=True) removes the Floor and all its Spaces."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.add_space(
        floor_id=floor.id,
        name="Kitchen",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    building.remove_floor(floor_id=floor.id, cascade=True)
    assert len(building.floors) == 0
    assert len(building.spaces) == 0


def test_building_remove_floor_invalid_id_rejected() -> None:
    """remove_floor() rejects unknown floor ids."""
    building = _make_building()
    with pytest.raises(DomainError):
        building.remove_floor(floor_id=DomainId.generate())


def test_building_remove_floor_decrements_storeys() -> None:
    """Removing an above-ground floor decrements storeys."""
    building = _make_building()
    building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.add_floor(index=1, name="First", height=Q_(3.0, "meter"))
    assert building.storeys == 2
    floor_to_remove = building.floors[0]
    building.remove_floor(floor_id=floor_to_remove.id)
    assert building.storeys == 1


def test_building_failed_operation_leaves_aggregate_unchanged() -> None:
    """A failed operation leaves revision and state unchanged."""
    building = _make_building()
    original_revision = building.revision
    original_floor_count = len(building.floors)
    with pytest.raises(DomainError):
        building.add_floor(index=0, name="Ground", height=Q_(0.0, "meter"))
    assert building.revision == original_revision
    assert len(building.floors) == original_floor_count


def test_building_structural_change_increments_revision_once() -> None:
    """Each successful structural change increments revision exactly once."""
    building = _make_building()
    building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    assert building.revision == 1
    building.add_floor(index=1, name="First", height=Q_(3.0, "meter"))
    assert building.revision == 2


def test_building_direct_attribute_assignment_blocked() -> None:
    """Direct assignment to tracked attributes raises AttributeError."""
    building = _make_building()
    with pytest.raises(AttributeError):
        building.revision = 99  # type: ignore[misc]
    with pytest.raises(AttributeError):
        building.project_id = DomainId.generate()  # type: ignore[misc]


def test_building_equality_by_id() -> None:
    """Two Building instances with the same id are equal."""
    bid = DomainId.generate()
    pid = DomainId.generate()
    now = datetime.now(tz=UTC)
    a = Building(id=bid, project_id=pid, revision=0, created_at=now, revised_at=now)
    b = Building(id=bid, project_id=pid, revision=9, created_at=now, revised_at=now)
    assert a == b


def test_building_inequality_by_different_id() -> None:
    """Two Building instances with different ids are not equal."""
    pid = DomainId.generate()
    now = datetime.now(tz=UTC)
    a = Building(
        id=DomainId.generate(),
        project_id=pid,
        revision=0,
        created_at=now,
        revised_at=now,
    )
    b = Building(
        id=DomainId.generate(),
        project_id=pid,
        revision=0,
        created_at=now,
        revised_at=now,
    )
    assert a != b


def test_building_hashing() -> None:
    """Building supports hashing by id."""
    bid = DomainId.generate()
    pid = DomainId.generate()
    now = datetime.now(tz=UTC)
    a = Building(id=bid, project_id=pid, revision=0, created_at=now, revised_at=now)
    b = Building(id=bid, project_id=pid, revision=9, created_at=now, revised_at=now)
    assert hash(a) == hash(b)
    assert {a, b} == {a}


def test_building_floors_property_returns_tuple() -> None:
    """floors property returns an immutable tuple."""
    building = _make_building()
    building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    floors = building.floors
    assert isinstance(floors, tuple)
    assert len(floors) == 1


def test_building_spaces_property_returns_tuple() -> None:
    """spaces property returns an immutable tuple."""
    building = _make_building()
    spaces = building.spaces
    assert isinstance(spaces, tuple)
    assert len(spaces) == 0


def test_building_validate_structural_completeness_no_floors_rejected() -> None:
    """validate_structural_completeness() rejects a Building with no Floors."""
    building = _make_building()
    with pytest.raises(DomainError):
        building.validate_structural_completeness()


def test_building_validate_structural_completeness_basement_only_rejected() -> None:
    """validate_structural_completeness() rejects a Building with only basements."""
    building = _make_building()
    building.add_floor(index=-1, name="Basement", height=Q_(3.0, "meter"))
    assert building.storeys == 0
    with pytest.raises(DomainError):
        building.validate_structural_completeness()


def test_building_validate_structural_completeness_above_ground_accepted() -> None:
    """validate_structural_completeness() accepts a Building with an above-ground Floor."""
    building = _make_building()
    building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.validate_structural_completeness()  # Should not raise


def test_building_validate_mvp_eligibility_one_above_ground_floor() -> None:
    """validate_mvp_eligibility() accepts exactly one above-ground Floor."""
    building = _make_building()
    building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.validate_mvp_eligibility()  # Should not raise


def test_building_validate_mvp_eligibility_one_above_ground_plus_basement() -> None:
    """validate_mvp_eligibility() accepts one above-ground Floor plus a basement."""
    building = _make_building()
    building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.add_floor(index=-1, name="Basement", height=Q_(3.0, "meter"))
    building.validate_mvp_eligibility()  # Should not raise


def test_building_validate_mvp_eligibility_two_above_ground_floors_rejected() -> None:
    """validate_mvp_eligibility() rejects two above-ground Floors."""
    building = _make_building()
    building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.add_floor(index=1, name="First", height=Q_(3.0, "meter"))
    assert building.storeys == 2
    with pytest.raises(DomainError):
        building.validate_mvp_eligibility()


def test_building_validate_mvp_eligibility_basement_only_rejected() -> None:
    """validate_mvp_eligibility() rejects a Building with only basements."""
    building = _make_building()
    building.add_floor(index=-1, name="Basement", height=Q_(3.0, "meter"))
    assert building.storeys == 0
    with pytest.raises(DomainError):
        building.validate_mvp_eligibility()


def test_building_validate_mvp_eligibility_no_floors_rejected() -> None:
    """validate_mvp_eligibility() rejects a Building with no Floors."""
    building = _make_building()
    with pytest.raises(DomainError):
        building.validate_mvp_eligibility()


def test_building_add_floor_duplicate_id_rejected() -> None:
    """add_floor() rejects when a generated Floor ID collides with an existing Floor."""
    building = _make_building()
    existing_id = DomainId.generate()
    building._floors.append(
        Floor(
            id=existing_id,
            building_id=building.id,
            index=0,
            name="Existing",
            height=Q_(3.0, "meter"),
        )
    )
    original_generate = DomainId.generate
    DomainId.generate = lambda: existing_id
    try:
        with pytest.raises(DomainError):
            building.add_floor(index=1, name="New", height=Q_(3.0, "meter"))
    finally:
        DomainId.generate = original_generate


def test_building_add_space_duplicate_id_rejected() -> None:
    """add_space() rejects when a generated Space ID collides with an existing Space."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    existing_id = DomainId.generate()
    building._spaces.append(
        Space(
            id=existing_id,
            floor_id=floor.id,
            name="Existing",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )
    )
    original_generate = DomainId.generate
    DomainId.generate = lambda: existing_id
    try:
        with pytest.raises(DomainError):
            building.add_space(
                floor_id=floor.id,
                name="New",
                room_type="bedroom",
                area=Q_(10.0, "meter**2"),
                clear_height=Q_(3.0, "meter"),
            )
    finally:
        DomainId.generate = original_generate


def test_building_remove_floor_cascade_atomic() -> None:
    """remove_floor(cascade=True) removes Floor and Spaces atomically, then increments revision once."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.add_space(
        floor_id=floor.id,
        name="Kitchen",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    original_revision = building.revision
    building.remove_floor(floor_id=floor.id, cascade=True)
    assert len(building.floors) == 0
    assert len(building.spaces) == 0
    assert building.revision == original_revision + 1


def test_building_remove_floor_default_rejects_with_spaces() -> None:
    """remove_floor() without cascade rejects a Floor containing Spaces and leaves state unchanged."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.add_space(
        floor_id=floor.id,
        name="Kitchen",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    original_revision = building.revision
    original_floor_count = len(building.floors)
    original_space_count = len(building.spaces)
    with pytest.raises(DomainError):
        building.remove_floor(floor_id=floor.id)
    assert building.revision == original_revision
    assert len(building.floors) == original_floor_count
    assert len(building.spaces) == original_space_count


def test_building_failed_add_space_leaves_aggregate_unchanged() -> None:
    """A failed add_space() leaves floors, spaces, and revision unchanged."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    original_revision = building.revision
    original_floor_count = len(building.floors)
    original_space_count = len(building.spaces)
    with pytest.raises(DomainError):
        building.add_space(
            floor_id=floor.id,
            name="Kitchen",
            room_type="kitchen",
            area=Q_(0.0, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )
    assert building.revision == original_revision
    assert len(building.floors) == original_floor_count
    assert len(building.spaces) == original_space_count


def test_building_failed_remove_floor_leaves_aggregate_unchanged() -> None:
    """A failed remove_floor() leaves floors, spaces, and revision unchanged."""
    building = _make_building()
    floor = building.add_floor(index=0, name="Ground", height=Q_(3.0, "meter"))
    building.add_space(
        floor_id=floor.id,
        name="Kitchen",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    original_revision = building.revision
    original_floor_count = len(building.floors)
    original_space_count = len(building.spaces)
    with pytest.raises(DomainError):
        building.remove_floor(floor_id=floor.id)  # No cascade, has spaces
    assert building.revision == original_revision
    assert len(building.floors) == original_floor_count
    assert len(building.spaces) == original_space_count
