"""Solar ingress solving for selectable longitude models."""

from scipy.optimize import brentq

from bengali_calendar.solar_position import METHODS, solar_longitude


def find_ingress(
    target: float,
    jd_start: float,
    jd_end: float,
    method: str = "drik",
) -> float:
    """Find the JD when solar longitude reaches ``target``.

    Default ``method="drik"`` preserves the existing API and behavior. Use
    ``method="suryasiddhanta"`` for the candidate Surya Siddhanta solar model.
    The supplied interval must bracket the ingress and span at most 2 degrees
    of solar motion.
    """
    if not 0.0 <= target < 360.0:
        raise ValueError("Target longitude must be in [0, 360).")
    if jd_start >= jd_end:
        raise ValueError("jd_start must be earlier than jd_end.")
    if method not in METHODS:
        raise ValueError(
            f"Unknown calculation method {method!r}; choose from {', '.join(METHODS)}."
        )

    longitude_at = lambda jd: solar_longitude(jd, method=method)
    start_lon = longitude_at(jd_start)
    end_lon = longitude_at(jd_end)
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
        advance = (longitude_at(jd) - start_lon) % 360.0
        return advance - offset

    return brentq(f, jd_start, jd_end, xtol=1e-10)
