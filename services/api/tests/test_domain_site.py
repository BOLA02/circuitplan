"""Unit tests for :mod:`circuitplan_domain.sites.site`."""

from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from circuitplan_domain.shared.exceptions import DomainError
from circuitplan_domain.shared.identifiers import DomainId
from circuitplan_domain.sites.site import LatLong, Site


def _make_site() -> Site:
    return Site.create(
        project_id=DomainId.generate(),
        latitude=9.0765,
        longitude=7.3986,
    )


def test_valid_site_creation() -> None:
    """A Site can be created with required fields."""
    project_id = DomainId.generate()
    site = Site.create(project_id=project_id, latitude=9.0765, longitude=7.3986)
    assert site.project_id == project_id
    assert site.coordinates.latitude == 9.0765
    assert site.coordinates.longitude == 7.3986


def test_site_identifier_behavior() -> None:
    """Site identity is a DomainId and supports equality/hash."""
    sid = DomainId.generate()
    site = Site(
        id=sid,
        project_id=DomainId.generate(),
        coordinates=LatLong(latitude=0.0, longitude=0.0),
    )
    assert site.id == sid
    assert hash(site.id) == hash(sid)


def test_site_to_project_relationship_by_id() -> None:
    """Site references its owning Project by DomainId, not by object reference."""
    project_id = DomainId.generate()
    site = Site.create(project_id=project_id, latitude=0.0, longitude=0.0)
    assert site.project_id == project_id


def test_site_invalid_latitude_too_high() -> None:
    """Latitude above 90 degrees raises DomainError."""
    with pytest.raises(DomainError):
        Site.create(project_id=DomainId.generate(), latitude=90.0001, longitude=0.0)


def test_site_invalid_latitude_too_low() -> None:
    """Latitude below -90 degrees raises DomainError."""
    with pytest.raises(DomainError):
        Site.create(project_id=DomainId.generate(), latitude=-90.0001, longitude=0.0)


def test_site_invalid_longitude_too_high() -> None:
    """Longitude above 180 degrees raises DomainError."""
    with pytest.raises(DomainError):
        Site.create(project_id=DomainId.generate(), latitude=0.0, longitude=180.0001)


def test_site_invalid_longitude_too_low() -> None:
    """Longitude below -180 degrees raises DomainError."""
    with pytest.raises(DomainError):
        Site.create(project_id=DomainId.generate(), latitude=0.0, longitude=-180.0001)


def test_site_boundary_latitudes_accepted() -> None:
    """Latitude exactly -90 and 90 are accepted."""
    Site.create(project_id=DomainId.generate(), latitude=-90.0, longitude=0.0)
    Site.create(project_id=DomainId.generate(), latitude=90.0, longitude=0.0)


def test_site_boundary_longitudes_accepted() -> None:
    """Longitude exactly -180 and 180 are accepted."""
    Site.create(project_id=DomainId.generate(), latitude=0.0, longitude=-180.0)
    Site.create(project_id=DomainId.generate(), latitude=0.0, longitude=180.0)


def test_site_optional_attributes() -> None:
    """Address, climate_zone, and weather_dataset_id are optional."""
    project_id = DomainId.generate()
    wds_id = DomainId.generate()
    site = Site.create(
        project_id=project_id,
        latitude=9.0765,
        longitude=7.3986,
        address="Plot 12, Abuja, Nigeria",
        climate_zone="tropical",
        weather_dataset_id=wds_id,
    )
    assert site.address == "Plot 12, Abuja, Nigeria"
    assert site.climate_zone == "tropical"
    assert site.weather_dataset_id == wds_id


def test_site_optional_attributes_default_to_none() -> None:
    """Optional attributes default to None when not supplied."""
    site = Site.create(project_id=DomainId.generate(), latitude=0.0, longitude=0.0)
    assert site.address is None
    assert site.climate_zone is None
    assert site.weather_dataset_id is None


def test_site_latlong_value_object() -> None:
    """LatLong is an immutable value object with validated coordinates."""
    coord = LatLong(latitude=9.0765, longitude=7.3986)
    assert coord.latitude == 9.0765
    assert coord.longitude == 7.3986
    with pytest.raises(FrozenInstanceError):
        coord.latitude = 0.0  # type: ignore[misc]


def test_site_latlong_invalid_range() -> None:
    """LatLong rejects out-of-range coordinates."""
    with pytest.raises(DomainError):
        LatLong(latitude=91.0, longitude=0.0)
    with pytest.raises(DomainError):
        LatLong(latitude=0.0, longitude=181.0)


def test_site_latlong_rejects_nan() -> None:
    """LatLong rejects NaN latitude and longitude."""
    import math

    with pytest.raises(DomainError):
        LatLong(latitude=math.nan, longitude=0.0)
    with pytest.raises(DomainError):
        LatLong(latitude=0.0, longitude=math.nan)


def test_site_latlong_rejects_infinity() -> None:
    """LatLong rejects positive and negative infinity."""
    with pytest.raises(DomainError):
        LatLong(latitude=float("inf"), longitude=0.0)
    with pytest.raises(DomainError):
        LatLong(latitude=float("-inf"), longitude=0.0)
    with pytest.raises(DomainError):
        LatLong(latitude=0.0, longitude=float("inf"))
    with pytest.raises(DomainError):
        LatLong(latitude=0.0, longitude=float("-inf"))


def test_site_immutable() -> None:
    """Site is frozen; attribute assignment raises."""
    site = _make_site()
    with pytest.raises(FrozenInstanceError):
        site.address = "changed"  # type: ignore[misc]


def test_site_equality_by_id() -> None:
    """Two Site instances with the same id are equal."""
    sid = DomainId.generate()
    project_id = DomainId.generate()
    a = Site(
        id=sid,
        project_id=project_id,
        coordinates=LatLong(latitude=9.0, longitude=7.0),
    )
    b = Site(
        id=sid,
        project_id=project_id,
        coordinates=LatLong(latitude=9.0, longitude=7.0),
        address="different",
    )
    assert a == b


def test_site_inequality_by_different_id() -> None:
    """Two Site instances with different ids are not equal."""
    project_id = DomainId.generate()
    a = Site(
        id=DomainId.generate(),
        project_id=project_id,
        coordinates=LatLong(latitude=9.0, longitude=7.0),
    )
    b = Site(
        id=DomainId.generate(),
        project_id=project_id,
        coordinates=LatLong(latitude=9.0, longitude=7.0),
    )
    assert a != b


def test_site_hashing() -> None:
    """Site supports hashing by id."""
    sid = DomainId.generate()
    project_id = DomainId.generate()
    a = Site(
        id=sid,
        project_id=project_id,
        coordinates=LatLong(latitude=9.0, longitude=7.0),
    )
    b = Site(
        id=sid,
        project_id=project_id,
        coordinates=LatLong(latitude=9.0, longitude=7.0),
    )
    assert hash(a) == hash(b)
    assert {a, b} == {a}
