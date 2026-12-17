"""Unit tests for :mod:`circuitplan_domain.buildings.floor`."""

from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from circuitplan_domain.buildings.floor import Floor, ureg
from circuitplan_domain.shared.exceptions import DomainError
from circuitplan_domain.shared.identifiers import DomainId

Q_ = ureg.Quantity


def test_valid_floor_creation() -> None:
    """A Floor can be created with required fields."""
    building_id = DomainId.generate()
    floor = Floor(
        id=DomainId.generate(),
        building_id=building_id,
        index=0,
        name="Ground",
        height=Q_(3.0, "meter"),
    )
    assert floor.building_id == building_id
    assert floor.index == 0
    assert floor.name == "Ground"
    assert floor.height.magnitude == 3.0
    assert floor.height.units == "meter"


def test_floor_factory_create_sets_defaults() -> None:
    """Floor.create() generates an id and validates inputs."""
    building_id = DomainId.generate()
    floor = Floor.create(
        building_id=building_id,
        index=0,
        name="Ground",
        height=Q_(3.0, "meter"),
    )
    assert isinstance(floor.id, DomainId)
    assert floor.building_id == building_id
    assert floor.index == 0
    assert floor.name == "Ground"
    assert floor.height.magnitude == 3.0


def test_floor_ground_index_zero_accepted() -> None:
    """Floor index 0 (ground level) is accepted."""
    Floor.create(
        building_id=DomainId.generate(),
        index=0,
        name="Ground",
        height=Q_(3.0, "meter"),
    )


def test_floor_negative_index_basement_accepted() -> None:
    """Floor index negative values (basements) are accepted."""
    Floor.create(
        building_id=DomainId.generate(),
        index=-1,
        name="Basement",
        height=Q_(3.0, "meter"),
    )
    Floor.create(
        building_id=DomainId.generate(),
        index=-3,
        name="Lower Basement",
        height=Q_(3.0, "meter"),
    )


def test_floor_positive_index_upper_level_accepted() -> None:
    """Floor index positive values (upper floors) are accepted."""
    Floor.create(
        building_id=DomainId.generate(),
        index=5,
        name="Fifth Floor",
        height=Q_(3.0, "meter"),
    )


def test_floor_non_integer_index_rejected() -> None:
    """Floor rejects non-integer indices."""
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0.5,  # type: ignore[arg-type]
            name="Bad",
            height=Q_(3.0, "meter"),
        )
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=True,  # type: ignore[arg-type]
            name="Bad",
            height=Q_(3.0, "meter"),
        )


def test_floor_empty_name_rejected() -> None:
    """Floor rejects empty names."""
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0,
            name="",
            height=Q_(3.0, "meter"),
        )


def test_floor_whitespace_name_rejected() -> None:
    """Floor rejects whitespace-only names."""
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0,
            name="   ",
            height=Q_(3.0, "meter"),
        )


def test_floor_non_positive_height_rejected() -> None:
    """Floor rejects non-positive heights."""
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0,
            name="Ground",
            height=Q_(0.0, "meter"),
        )
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0,
            name="Ground",
            height=Q_(-1.0, "meter"),
        )


def test_floor_height_nan_rejected() -> None:
    """Floor rejects NaN height magnitudes."""
    import math

    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0,
            name="Ground",
            height=Q_(math.nan, "meter"),
        )


def test_floor_height_positive_infinity_rejected() -> None:
    """Floor rejects positive infinity height magnitudes."""
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0,
            name="Ground",
            height=Q_(float("inf"), "meter"),
        )


def test_floor_height_negative_infinity_rejected() -> None:
    """Floor rejects negative infinity height magnitudes."""
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0,
            name="Ground",
            height=Q_(float("-inf"), "meter"),
        )


def test_floor_height_non_quantity_rejected() -> None:
    """Floor rejects non-Pint-Quantity height values."""
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0,
            name="Ground",
            height=3.0,  # type: ignore[arg-type]
        )


def test_floor_height_incompatible_dimensions_rejected() -> None:
    """Floor rejects height quantities with non-length dimensions."""
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0,
            name="Ground",
            height=Q_(3.0, "second"),
        )
    with pytest.raises(DomainError):
        Floor.create(
            building_id=DomainId.generate(),
            index=0,
            name="Ground",
            height=Q_(3.0, "kilogram"),
        )


def test_floor_height_equivalent_units_normalized() -> None:
    """Floor height accepts equivalent units and normalises to metres."""
    floor = Floor.create(
        building_id=DomainId.generate(),
        index=0,
        name="Ground",
        height=Q_(300.0, "centimeter"),
    )
    assert floor.height.magnitude == 3.0
    assert floor.height.units == "meter"

    floor2 = Floor.create(
        building_id=DomainId.generate(),
        index=1,
        name="First",
        height=Q_(9.84252, "foot"),
    )
    assert abs(floor2.height.magnitude - 3.0) < 0.01
    assert floor2.height.units == "meter"


def test_floor_immutable() -> None:
    """Floor is frozen; attribute assignment raises."""
    floor = Floor.create(
        building_id=DomainId.generate(),
        index=0,
        name="Ground",
        height=Q_(3.0, "meter"),
    )
    with pytest.raises(FrozenInstanceError):
        floor.name = "Changed"  # type: ignore[misc]


def test_floor_equality_by_id() -> None:
    """Two Floor instances with the same id are equal."""
    fid = DomainId.generate()
    bid = DomainId.generate()
    a = Floor(id=fid, building_id=bid, index=0, name="A", height=Q_(3.0, "meter"))
    b = Floor(id=fid, building_id=bid, index=1, name="B", height=Q_(4.0, "meter"))
    assert a == b


def test_floor_inequality_by_different_id() -> None:
    """Two Floor instances with different ids are not equal."""
    bid = DomainId.generate()
    a = Floor(
        id=DomainId.generate(),
        building_id=bid,
        index=0,
        name="A",
        height=Q_(3.0, "meter"),
    )
    b = Floor(
        id=DomainId.generate(),
        building_id=bid,
        index=0,
        name="A",
        height=Q_(3.0, "meter"),
    )
    assert a != b


def test_floor_hashing() -> None:
    """Floor supports hashing by id."""
    fid = DomainId.generate()
    bid = DomainId.generate()
    a = Floor(id=fid, building_id=bid, index=0, name="A", height=Q_(3.0, "meter"))
    b = Floor(id=fid, building_id=bid, index=1, name="B", height=Q_(4.0, "meter"))
    assert hash(a) == hash(b)
    assert {a, b} == {a}
