
from scipy.optimize import brentq

from bengali_calendar.solar_position import solar_longitude


def find_ingress(target: float, jd_start: float, jd_end: float) -> float:
    if not 0.0 <= target < 360.0:
        raise ValueError("Target longitude must be in [0, 360).")
    if jd_start >= jd_end:
        raise ValueError("jd_start must be earlier than jd_end.")

    start_lon = solar_longitude(jd_start)
    end_lon = solar_longitude(jd_end)
    span = (end_lon - start_lon) % 360.0

    if not 0.0 < span <= 2.0:
        raise ValueError("Interval must span at most 2° of solar motion.")

    offset = (target - start_lon) % 360.0
    if offset == 0.0:
        return jd_start
    if offset > span:
        raise ValueError("The interval does not bracket the requested ingress.")
    if offset == span:
        return jd_end

    def f(jd: float) -> float:
        advance = (solar_longitude(jd) - start_lon) % 360.0
        return advance - offset

    return brentq(f, jd_start, jd_end, xtol=1e-10)
