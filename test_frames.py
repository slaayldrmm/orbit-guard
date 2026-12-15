import math

import numpy as np
from sgp4.propagation import gstime

from frames import geodetic_to_ecef, gmst_rad, teme_to_ecef

JD_SAMPLES = [2451545.0, 2459000.5, 2461391.25, 2461391.75]


def test_gmst_at_j2000_matches_known_value():
    assert math.isclose(math.degrees(gmst_rad(2451545.0)), 280.46061837, abs_tol=1e-6)


def test_gmst_matches_sgp4_library():
    for jd in JD_SAMPLES:
        assert math.isclose(gmst_rad(jd), gstime(jd), abs_tol=1e-9)


def test_equator_prime_meridian_sea_level():
    r = geodetic_to_ecef(0.0, 0.0, 0.0)
    assert np.allclose(r, [6378.137, 0.0, 0.0], atol=1e-6)


def test_north_pole_is_on_polar_axis():
    r = geodetic_to_ecef(90.0, 0.0, 0.0)
    assert abs(r[0]) < 1e-6
    assert abs(r[1]) < 1e-6
    assert math.isclose(r[2], 6356.752314, abs_tol=1e-3)


def test_rotation_preserves_distance_from_earth_center():
    r_teme = np.array([-1318.07, -4210.25, 5153.66])
    for jd in JD_SAMPLES:
        r_ecef = teme_to_ecef(r_teme, jd)
        assert math.isclose(
            np.linalg.norm(r_ecef), np.linalg.norm(r_teme), rel_tol=1e-12
        )

