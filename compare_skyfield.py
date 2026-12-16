import glob
import json
from datetime import datetime, timedelta, timezone

from sgp4.api import Satrec, jday
from skyfield.api import EarthSatellite, load, wgs84

from config import get_observer
from look_angles import look_angles

STEP_MINUTES = 1
STEPS = 2880
MIN_ELEVATION_FOR_AZIMUTH = 10.0


def load_latest_record():
    path = sorted(glob.glob("data/raw/spacetrack/*.json"))[-1]
    with open(path, encoding="utf-8") as f:
        return json.load(f)[0]


def our_angles(sat, when, obs):
    jd, fr = jday(
        when.year, when.month, when.day,
        when.hour, when.minute, when.second + when.microsecond / 1e6,
    )
    err, r, v = sat.sgp4(jd, fr)
    if err != 0:
        raise RuntimeError(f"SGP4 hata kodu: {err}")
    return look_angles(r, jd + fr, obs.lat_deg, obs.lon_deg, obs.alt_m)


def skyfield_angles(sf_sat, ts, when, site):
    alt, az, dist = (sf_sat - site).at(ts.from_datetime(when)).altaz()
    return az.degrees, alt.degrees, dist.km


def angle_gap(a, b):
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


if __name__ == "__main__":
    obs = get_observer()
    record = load_latest_record()
    line1, line2 = record["TLE_LINE1"], record["TLE_LINE2"]
    epoch = datetime.fromisoformat(record["EPOCH"]).replace(tzinfo=timezone.utc)

    sat = Satrec.twoline2rv(line1, line2)
    ts = load.timescale()
    sf_sat = EarthSatellite(line1, line2, record["OBJECT_NAME"], ts)
    site = wgs84.latlon(obs.lat_deg, obs.lon_deg, elevation_m=obs.alt_m)

    range_diffs = []
    el_diffs = []
    az_diffs = []
    above_horizon = 0

    for k in range(STEPS):
        when = epoch + timedelta(minutes=STEP_MINUTES * k)
        az1, el1, rng1 = our_angles(sat, when, obs)
        az2, el2, rng2 = skyfield_angles(sf_sat, ts, when, site)
        range_diffs.append(abs(rng1 - rng2))
        el_diffs.append(abs(el1 - el2))
        if el1 > MIN_ELEVATION_FOR_AZIMUTH:
            az_diffs.append(angle_gap(az1, az2))
        if el1 > 0:
            above_horizon += 1

    print(f"Örnek sayısı: {STEPS}")
    print(f"Ufkun üstündeki örnek: {above_horizon}")
    print(f"En büyük menzil farkı (km): {max(range_diffs):.6f}")
    print(f"En büyük yükseklik açısı farkı (derece): {max(el_diffs):.6f}")
    if az_diffs:
        print(
            f"En büyük azimut farkı (derece, yükseklik > "
            f"{MIN_ELEVATION_FOR_AZIMUTH:.0f}): {max(az_diffs):.6f}"
        )
    else:
        print("Azimut karşılaştırması için yeterince yüksek örnek yok.")


