from datetime import datetime, timezone

from sgp4.api import Satrec

from config import get_observer
from fetch_tles import get_tles, parse_tles
from passes import find_passes
from tzconfig import get_timezone

ISS_NORAD_ID = 25544


def main():
    obs = get_observer()
    tz = get_timezone()
    records = parse_tles(get_tles())
    iss = next(r for r in records if r["norad_id"] == ISS_NORAD_ID)
    sat = Satrec.twoline2rv(iss["line1"], iss["line2"])
    start = datetime.now(timezone.utc)
    found = find_passes(sat, obs, start, hours=48, min_elevation=10.0)
    print(f"Uydu: {iss['name']}")
    print(f"Saat dilimi: {tz.key}")
    print(f"Bulunan geçiş sayısı: {len(found)}")
    for p in found:
        rise = p.rise_time.astimezone(tz)
        peak = p.max_time.astimezone(tz)
        print(
            f"{rise:%Y-%m-%d %H:%M:%S}  "
            f"tepe {peak:%H:%M:%S}  "
            f"süre {p.duration_s:5.0f} s  "
            f"maks yükseklik {p.max_el:5.1f}°  "
            f"doğuş az {p.rise_az:5.1f}°  batış az {p.set_az:5.1f}°"
        )


if __name__ == "__main__":
    main()

