import math
from datetime import datetime, timezone

import requests
from sgp4.api import Satrec, jday

URL = "https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=tle"


def fetch_tle(url=URL):
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    lines = [line.strip() for line in resp.text.strip().splitlines()]
    return lines[0], lines[1], lines[2]


def position_now(line1, line2):
    sat = Satrec.twoline2rv(line1, line2)
    now = datetime.now(timezone.utc)
    jd, fr = jday(
        now.year, now.month, now.day,
        now.hour, now.minute, now.second + now.microsecond / 1e6,
    )
    err, r, v = sat.sgp4(jd, fr)
    if err != 0:
        raise RuntimeError(f"SGP4 hata kodu: {err}")
    return r, v


if __name__ == "__main__":
    name, l1, l2 = fetch_tle()
    r, v = position_now(l1, l2)

    dist = math.sqrt(sum(c * c for c in r))
    speed = math.sqrt(sum(c * c for c in v))
    altitude = dist - 6378.137

    print(f"Uydu: {name}")
    print(f"Konum (km, TEME): {r}")
    print(f"Hız: {speed:.2f} km/s")
    print(f"Yaklaşık irtifa: {altitude:.0f} km")

