import math

import pytest

from look_angles import ecef_look_angles

SURFACE_X = 6378.137


def angle_gap(a, b):
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


def test_overhead_satellite_has_90_degree_elevation():
    az, el, rng = ecef_look_angles([SURFACE_X + 500.0, 0.0, 0.0], 0.0, 0.0, 0.0)
    assert math.isclose(el, 90.0, abs_tol=1e-6)
    assert math.isclose(rng, 500.0, abs_tol=1e-6)


def test_satellite_straight_below_has_minus_90_degree_elevation():
    az, el, rng = ecef_look_angles([SURFACE_X - 100.0, 0.0, 0.0], 0.0, 0.0, 0.0)
    assert math.isclose(el, -90.0, abs_tol=1e-6)
    assert math.isclose(rng, 100.0, abs_tol=1e-6)


@pytest.mark.parametrize(
    "dy, dz, expected_az",
    [
        (0.0, 1000.0, 0.0),
        (1000.0, 0.0, 90.0),
        (0.0, -1000.0, 180.0),
        (-1000.0, 0.0, 270.0),
    ],
)
def test_horizontal_directions(dy, dz, expected_az):
    az, el, rng = ecef_look_angles([SURFACE_X, dy, dz], 0.0, 0.0, 0.0)
    assert angle_gap(az, expected_az) < 1e-6
    assert math.isclose(el, 0.0, abs_tol=1e-6)
    assert math.isclose(rng, 1000.0, abs_tol=1e-6)


def test_elevation_is_positive_when_satellite_is_above_horizon():
    az, el, rng = ecef_look_angles([SURFACE_X + 500.0, 500.0, 0.0], 0.0, 0.0, 0.0)
    assert math.isclose(el, 45.0, abs_tol=1e-6)
    assert angle_gap(az, 90.0) < 1e-6

