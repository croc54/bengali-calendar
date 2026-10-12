
from scipy.optimize import brentq

from bengali_calendar.solar_position import solar_longitude


def angular_difference(longitude: float, target: float) -> float:
    return (longitude - target + 180.0) % 360.0 - 180.0


def find_ingress(target: float, jd_start: float, jd_end: float) -> float:
    if not 0.0 <= target < 360.0:
        raise ValueError("Target longitude must be in [0, 360).")
    if jd_start >= jd_end:
        raise ValueError("jd_start must be earlier than jd_end.")

    start = angular_difference(solar_longitude(jd_start), target)
    end = angular_difference(solar_longitude(jd_end), target)

    if start == 0.0:
        return jd_start
    if end == 0.0:
        return jd_end
    if start * end > 0.0:
        raise ValueError("The interval does not bracket the requested ingress.")

    return brentq(
        lambda jd: angular_difference(solar_longitude(jd), target),
        jd_start,
        jd_end,
        xtol=1e-10,
    )
