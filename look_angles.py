import math

import numpy as np

from frames import geodetic_to_ecef, teme_to_ecef


def enu_matrix(lat_deg, lon_deg):
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    sin_lat, cos_lat = math.sin(lat), math.cos(lat)
    sin_lon, cos_lon = math.sin(lon), math.cos(lon)
    return np.array(
        [
            [-sin_lon, cos_lon, 0.0],
            [-sin_lat * cos_lon, -sin_lat * sin_lon, cos_lat],
            [cos_lat * cos_lon, cos_lat * sin_lon, sin_lat],
        ]
    )


def ecef_look_angles(r_sat_ecef, lat_deg, lon_deg, alt_m):
    r_obs = geodetic_to_ecef(lat_deg, lon_deg, alt_m)
    diff = np.asarray(r_sat_ecef, dtype=float) - r_obs
    east, north, up = enu_matrix(lat_deg, lon_deg) @ diff
    range_km = math.sqrt(east**2 + north**2 + up**2)
    azimuth = math.degrees(math.atan2(east, north)) % 360.0
    elevation = math.degrees(math.asin(up / range_km))
    return azimuth, elevation, range_km


def look_angles(r_teme_km, jd_ut1, lat_deg, lon_deg, alt_m):
    r_sat_ecef = teme_to_ecef(r_teme_km, jd_ut1)
    return ecef_look_angles(r_sat_ecef, lat_deg, lon_deg, alt_m)

