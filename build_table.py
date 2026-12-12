import math
from pathlib import Path

import pandas as pd
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime

from fetch_tles import get_tles, parse_tles

MU = 398600.4418
EARTH_RADIUS_KM = 6378.137
PROCESSED_DIR = Path("data/processed")


def build_row(record):
    sat = Satrec.twoline2rv(record["line1"], record["line2"])
    if sat.no_kozai <= 0:
        return None
    n_rad_s = sat.no_kozai / 60.0
    a = (MU / n_rad_s**2) ** (1.0 / 3.0)
    return {
        "norad_id": record["norad_id"],
        "name": record["name"],
        "epoch": sat_epoch_datetime(sat),
        "inclination_deg": math.degrees(sat.inclo),
        "eccentricity": sat.ecco,
        "mean_motion_rev_day": sat.no_kozai * 1440.0 / (2.0 * math.pi),
        "raan_deg": math.degrees(sat.nodeo),
        "arg_perigee_deg": math.degrees(sat.argpo),
        "mean_anomaly_deg": math.degrees(sat.mo),
        "bstar": sat.bstar,
        "perigee_km": a * (1.0 - sat.ecco) - EARTH_RADIUS_KM,
        "apogee_km": a * (1.0 + sat.ecco) - EARTH_RADIUS_KM,
        "line1": record["line1"],
        "line2": record["line2"],
    }


def build_table(records):
    rows = []
    skipped = 0
    for record in records:
        try:
            row = build_row(record)
        except ValueError:
            skipped += 1
            continue
        if row is None:
            skipped += 1
            continue
        rows.append(row)
    return pd.DataFrame(rows), skipped


if __name__ == "__main__":
    raw_path = get_tles()
    records = parse_tles(raw_path)
    df, skipped = build_table(records)
    df = df.drop_duplicates(subset=["norad_id", "epoch"])

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / (raw_path.stem + ".parquet")
    df.to_parquet(out_path, index=False)

    print(f"Ham kayıt: {len(records)}")
    print(f"Atlanan kayıt: {skipped}")
    print(f"Tablodaki satır: {len(df)}")
    print(f"Yazılan dosya: {out_path}")
    print(df[["name", "inclination_deg", "perigee_km", "apogee_km"]].head())


