from datetime import datetime, timedelta, timezone

from sgp4.api import Satrec
from skyfield.api import EarthSatellite, load, wgs84

from config import get_observer
from fetch_tles import get_tles, parse_tles
from passes import find_passes

ISS_NORAD_ID = 25544
HOURS = 48
MIN_ELEVATION = 10.0
MAX_MATCH_GAP_S = 300.0


def skyfield_passes(line1, line2, name, obs, start, hours, min_elevation):
    ts = load.timescale()
    sf_sat = EarthSatellite(line1, line2, name, ts)
    site = wgs84.latlon(obs.lat_deg, obs.lon_deg, elevation_m=obs.alt_m)
    t0 = ts.from_datetime(start)
    t1 = ts.from_datetime(start + timedelta(hours=hours))
    times, events = sf_sat.find_events(site, t0, t1, altitude_degrees=min_elevation)
    result = []
    current = {}
    for t, event in zip(times, events):
        when = t.utc_datetime()
        if event == 0:
            current = {"rise": when}
        elif event == 1 and "rise" in current:
            current["peak"] = when
        elif event == 2 and "rise" in current and "peak" in current:
            current["set"] = when
            result.append(current)
            current = {}
    return result


def seconds_between(a, b):
    return abs((a - b).total_seconds())


def main():
    obs = get_observer()
    iss = next(r for r in parse_tles(get_tles()) if r["norad_id"] == ISS_NORAD_ID)
    sat = Satrec.twoline2rv(iss["line1"], iss["line2"])
    start = datetime.now(timezone.utc)

    ours = find_passes(sat, obs, start, HOURS, min_elevation=MIN_ELEVATION)
    theirs = skyfield_passes(
        iss["line1"], iss["line2"], iss["name"], obs, start, HOURS, MIN_ELEVATION
    )

    print(f"Bizim geçiş sayısı: {len(ours)}")
    print(f"Skyfield geçiş sayısı: {len(theirs)}")

    rise_diffs = []
    peak_diffs = []
    set_diffs = []
    unmatched = 0
    for mine in ours:
        match = min(theirs, key=lambda p: seconds_between(p["rise"], mine.rise_time), default=None)
        if match is None or seconds_between(match["rise"], mine.rise_time) > MAX_MATCH_GAP_S:
            unmatched += 1
            continue
        rise_diffs.append(seconds_between(match["rise"], mine.rise_time))
        peak_diffs.append(seconds_between(match["peak"], mine.max_time))
        set_diffs.append(seconds_between(match["set"], mine.set_time))

    print(f"Eşleşen geçiş: {len(rise_diffs)}")
    print(f"Eşleşmeyen geçiş: {unmatched}")
    if rise_diffs:
        print(f"En büyük doğuş zamanı farkı (s): {max(rise_diffs):.3f}")
        print(f"En büyük tepe zamanı farkı (s): {max(peak_diffs):.3f}")
        print(f"En büyük batış zamanı farkı (s): {max(set_diffs):.3f}")


if __name__ == "__main__":
    main()

