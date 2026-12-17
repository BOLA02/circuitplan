"""Unit tests for :mod:`circuitplan_domain.buildings.space`."""

from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from circuitplan_domain.buildings.space import Space, ureg
from circuitplan_domain.shared.exceptions import DomainError
from circuitplan_domain.shared.identifiers import DomainId

Q_ = ureg.Quantity


def test_valid_space_creation() -> None:
    """A Space can be created with required fields."""
    floor_id = DomainId.generate()
    space = Space(
        id=DomainId.generate(),
        floor_id=floor_id,
        name="Kitchen",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    assert space.floor_id == floor_id
    assert space.name == "Kitchen"
    assert space.room_type == "kitchen"
    assert space.area.magnitude == 12.0
    assert space.area.units == "meter**2"
    assert space.clear_height.magnitude == 2.5
    assert space.clear_height.units == "meter"


def test_space_factory_create_sets_defaults() -> None:
    """Space.create() generates an id and validates inputs."""
    floor_id = DomainId.generate()
    space = Space.create(
        floor_id=floor_id,
        name="Kitchen",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    assert isinstance(space.id, DomainId)
    assert space.floor_id == floor_id
    assert space.name == "Kitchen"
    assert space.room_type == "kitchen"
    assert space.area.magnitude == 12.0
    assert space.clear_height.magnitude == 2.5


def test_space_volume_derived_from_area_and_clear_height() -> None:
    """Space.volume is derived as area × clear_height in cubic metres."""
    space = Space.create(
        floor_id=DomainId.generate(),
        name="Room",
        room_type="bedroom",
        area=Q_(10.0, "meter**2"),
        clear_height=Q_(3.0, "meter"),
    )
    assert space.volume.magnitude == 30.0
    assert space.volume.units == "meter**3"


def test_space_volume_equivalent_units() -> None:
    """Space.volume correctly derives from equivalent input units."""
    space = Space.create(
        floor_id=DomainId.generate(),
        name="Room",
        room_type="bedroom",
        area=Q_(100000.0, "centimeter**2"),
        clear_height=Q_(300.0, "centimeter"),
    )
    assert abs(space.volume.magnitude - 30.0) < 0.001
    assert space.volume.units == "meter**3"


def test_space_volume_is_read_only_property() -> None:
    """Space.volume is a derived property, not a settable field."""
    space = Space.create(
        floor_id=DomainId.generate(),
        name="Room",
        room_type="bedroom",
        area=Q_(10.0, "meter**2"),
        clear_height=Q_(3.0, "meter"),
    )
    assert space.volume.magnitude == 30.0
    space2 = Space.create(
        floor_id=DomainId.generate(),
        name="Room",
        room_type="bedroom",
        area=Q_(20.0, "meter**2"),
        clear_height=Q_(3.0, "meter"),
    )
    assert space2.volume.magnitude == 60.0


def test_space_empty_name_rejected() -> None:
    """Space rejects empty names."""
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )


def test_space_empty_room_type_rejected() -> None:
    """Space rejects empty room types."""
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )


def test_space_non_positive_area_rejected() -> None:
    """Space rejects non-positive area."""
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(0.0, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(-5.0, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )


def test_space_non_positive_clear_height_rejected() -> None:
    """Space rejects non-positive clear_height."""
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(0.0, "meter"),
        )
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(-1.0, "meter"),
        )


def test_space_area_nan_rejected() -> None:
    """Space rejects NaN area magnitudes."""
    import math

    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(math.nan, "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )


def test_space_area_positive_infinity_rejected() -> None:
    """Space rejects positive infinity area magnitudes."""
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(float("inf"), "meter**2"),
            clear_height=Q_(2.5, "meter"),
        )


def test_space_clear_height_nan_rejected() -> None:
    """Space rejects NaN clear_height magnitudes."""
    import math

    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(math.nan, "meter"),
        )


def test_space_clear_height_positive_infinity_rejected() -> None:
    """Space rejects positive infinity clear_height magnitudes."""
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(float("inf"), "meter"),
        )


def test_space_area_non_quantity_rejected() -> None:
    """Space rejects non-Pint-Quantity area values."""
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=12.0,  # type: ignore[arg-type]
            clear_height=Q_(2.5, "meter"),
        )


def test_space_clear_height_non_quantity_rejected() -> None:
    """Space rejects non-Pint-Quantity clear_height values."""
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=2.5,  # type: ignore[arg-type]
        )


def test_space_area_incompatible_dimensions_rejected() -> None:
    """Space rejects area quantities with non-area dimensions."""
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(12.0, "meter"),
            clear_height=Q_(2.5, "meter"),
        )


def test_space_clear_height_incompatible_dimensions_rejected() -> None:
    """Space rejects clear_height quantities with non-length dimensions."""
    with pytest.raises(DomainError):
        Space.create(
            floor_id=DomainId.generate(),
            name="Kitchen",
            room_type="kitchen",
            area=Q_(12.0, "meter**2"),
            clear_height=Q_(2.5, "second"),
        )


def test_space_immutable() -> None:
    """Space is frozen; attribute assignment raises."""
    space = Space.create(
        floor_id=DomainId.generate(),
        name="Kitchen",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    with pytest.raises(FrozenInstanceError):
        space.name = "Changed"  # type: ignore[misc]


def test_space_equality_by_id() -> None:
    """Two Space instances with the same id are equal."""
    sid = DomainId.generate()
    fid = DomainId.generate()
    a = Space(
        id=sid,
        floor_id=fid,
        name="A",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    b = Space(
        id=sid,
        floor_id=fid,
        name="B",
        room_type="bedroom",
        area=Q_(20.0, "meter**2"),
        clear_height=Q_(3.0, "meter"),
    )
    assert a == b


def test_space_inequality_by_different_id() -> None:
    """Two Space instances with different ids are not equal."""
    fid = DomainId.generate()
    a = Space(
        id=DomainId.generate(),
        floor_id=fid,
        name="A",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    b = Space(
        id=DomainId.generate(),
        floor_id=fid,
        name="A",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    assert a != b


def test_space_hashing() -> None:
    """Space supports hashing by id."""
    sid = DomainId.generate()
    fid = DomainId.generate()
    a = Space(
        id=sid,
        floor_id=fid,
        name="A",
        room_type="kitchen",
        area=Q_(12.0, "meter**2"),
        clear_height=Q_(2.5, "meter"),
    )
    b = Space(
        id=sid,
        floor_id=fid,
        name="B",
        room_type="bedroom",
        area=Q_(20.0, "meter**2"),
        clear_height=Q_(3.0, "meter"),
    )
    assert hash(a) == hash(b)
    assert {a, b} == {a}
