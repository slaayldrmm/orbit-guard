from dataclasses import dataclass
from datetime import datetime, timedelta

from sgp4.api import jday

from look_angles import look_angles


@dataclass(frozen=True)
class Pass:
    rise_time: datetime
    rise_az: float
    max_time: datetime
    max_el: float
    max_az: float
    set_time: datetime
    set_az: float

    @property
    def duration_s(self):
        return (self.set_time - self.rise_time).total_seconds()


def look_at(sat, when, obs):
    jd, fr = jday(
        when.year, when.month, when.day,
        when.hour, when.minute, when.second + when.microsecond / 1e6,
    )
    err, r, v = sat.sgp4(jd, fr)
    if err != 0:
        raise RuntimeError(f"SGP4 hata kodu: {err}")
    return look_angles(r, jd + fr, obs.lat_deg, obs.lon_deg, obs.alt_m)


def elevation_at(sat, when, obs):
    try:
        return look_at(sat, when, obs)[1]
    except RuntimeError:
        return -90.0


def refine_crossing(sat, obs, t_low, t_high, threshold, tolerance_s=0.01):
    low_below = elevation_at(sat, t_low, obs) < threshold
    while (t_high - t_low).total_seconds() > tolerance_s:
        mid = t_low + (t_high - t_low) / 2
        mid_below = elevation_at(sat, mid, obs) < threshold
        if mid_below == low_below:
            t_low = mid
        else:
            t_high = mid
    return t_high


def find_peak(sat, obs, t_start, t_end, iterations=40):
    lo, hi = t_start, t_end
    for _ in range(iterations):
        third = (hi - lo) / 3
        m1 = lo + third
        m2 = hi - third
        if elevation_at(sat, m1, obs) < elevation_at(sat, m2, obs):
            lo = m1
        else:
            hi = m2
    return lo + (hi - lo) / 2


def build_pass(sat, obs, rise, peak, set_time):
    rise_az = look_at(sat, rise, obs)[0]
    max_az, max_el, _ = look_at(sat, peak, obs)
    set_az = look_at(sat, set_time, obs)[0]
    return Pass(rise, rise_az, peak, max_el, max_az, set_time, set_az)


def find_passes(sat, obs, start, hours, step_s=30, min_elevation=10.0):
    end = start + timedelta(hours=hours)
    step = timedelta(seconds=step_s)
    found = []
    rise = None
    t_prev = start
    above_prev = elevation_at(sat, t_prev, obs) >= min_elevation
    t = start + step
    while t <= end:
        above = elevation_at(sat, t, obs) >= min_elevation
        if above and not above_prev:
            rise = refine_crossing(sat, obs, t_prev, t, min_elevation)
        elif above_prev and not above and rise is not None:
            set_time = refine_crossing(sat, obs, t_prev, t, min_elevation)
            peak = find_peak(sat, obs, rise, set_time)
            found.append(build_pass(sat, obs, rise, peak, set_time))
            rise = None
        above_prev = above
        t_prev = t
        t += step
    return found

