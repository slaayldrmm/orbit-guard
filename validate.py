import numpy as np
import pandas as pd

MAX_AGE_DAYS = 30
MAX_FUTURE_DAYS = 1


def tle_checksum_ok(line):
    if len(line) != 69:
        return False
    if not line[68].isdigit():
        return False
    total = 0
    for ch in line[:68]:
        if ch.isdigit():
            total += int(ch)
        elif ch == "-":
            total += 1
    return total % 10 == int(line[68])


def validate_table(df, now=None, max_age_days=MAX_AGE_DAYS, max_future_days=MAX_FUTURE_DAYS):
    if now is None:
        now = pd.Timestamp.now(tz="UTC")

    newest = now + pd.Timedelta(days=max_future_days)

    checks = {
        "checksum": df["line1"].map(tle_checksum_ok) & df["line2"].map(tle_checksum_ok),
        "eccentricity": (df["eccentricity"] >= 0) & (df["eccentricity"] < 1),
        "inclination": df["inclination_deg"].between(0, 180),
        "mean_motion": (df["mean_motion_rev_day"] > 0) & (df["mean_motion_rev_day"] < 20),
        "perigee": df["perigee_km"] > 0,
        "bstar_finite": np.isfinite(df["bstar"]),
        "epoch_not_future": df["epoch"] <= newest,
    }
    if max_age_days is not None:
        oldest = now - pd.Timedelta(days=max_age_days)
        checks["epoch_not_stale"] = df["epoch"] >= oldest

    valid = pd.Series(True, index=df.index)
    reasons = pd.Series("", index=df.index)
    report = {}
    for name, passed in checks.items():
        report[name] = int((~passed).sum())
        valid &= passed
        reasons = reasons.where(passed, reasons + name + ";")

    rejected = df[~valid].copy()
    rejected["reject_reasons"] = reasons[~valid].str.rstrip(";")
    return df[valid].copy(), rejected, report


