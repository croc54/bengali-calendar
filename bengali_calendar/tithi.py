"""Tithi calculations with selectable Drik and Surya Siddhanta longitudes."""

from datetime import date, datetime, timedelta, timezone

import swisseph as swe
from scipy.optimize import brentq

from bengali_calendar.lunar_position import lunar_longitude
from bengali_calendar.solar_position import METHODS, solar_longitude
from bengali_calendar.ss_solar_position import ss_elongation
from bengali_calendar.sunrise import IST, sunrise


def elongation(jd: float, method: str = "drik") -> float:
    """Return Moon-minus-Sun longitude in degrees [0, 360)."""
    if method not in METHODS:
        raise ValueError(
            f"Unknown calculation method {method!r}; choose from {', '.join(METHODS)}."
        )
    if method == "suryasiddhanta":
        return ss_elongation(jd)
    return (lunar_longitude(jd) - solar_longitude(jd, method=method)) % 360.0


def tithi_from_elongation(angle: float) -> int:
    if not 0.0 <= angle < 360.0:
        raise ValueError("Elongation must be in [0, 360).")

    return int(angle // 12.0) + 1


def tithi_number(jd: float, method: str = "drik") -> int:
    """Return tithi number 1–30 at Julian day ``jd`` using the selected model."""
    return tithi_from_elongation(elongation(jd, method=method))


def tithi_end(jd: float, method: str = "drik") -> float:
    """Return the next tithi boundary as a Julian day using the selected model."""
    start = elongation(jd, method=method)
    offset = 12.0 - start % 12.0

    def f(current_jd: float) -> float:
        advance = (elongation(current_jd, method=method) - start) % 360.0
        return advance - offset

    return brentq(f, jd, jd + 2.0, xtol=1e-10)


def julian_day_utc(instant: datetime) -> float:
    utc = instant.astimezone(timezone.utc)
    hour = (
        utc.hour
        + utc.minute / 60
        + utc.second / 3600
        + utc.microsecond / 3_600_000_000
    )
    return swe.julday(utc.year, utc.month, utc.day, hour)


def jd_to_ist(jd: float) -> datetime:
    utc = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
    return (utc + timedelta(days=jd - 2451545.0)).astimezone(IST)


def sunrise_tithi(
    date_local: date, method: str = "drik"
) -> tuple[int, datetime]:
    """Return the tithi at Kolkata sunrise and its ending time in IST.

    Sunrise is calculated for Kolkata by ``sunrise()``. The selected method
    determines the Sun/Moon longitudes used for elongation and tithi end.
    """
    if method not in METHODS:
        raise ValueError(
            f"Unknown calculation method {method!r}; choose from {', '.join(METHODS)}."
        )
    sunrise_time = sunrise(date_local)
    jd = julian_day_utc(sunrise_time)
    return tithi_number(jd, method=method), jd_to_ist(tithi_end(jd, method=method))


if __name__ == "__main__":
    day = date(2026, 4, 14)
    for calculation_method in METHODS:
        number, ending = sunrise_tithi(day, method=calculation_method)
        print(f"{calculation_method}: {day}, tithi={number}, ends={ending.isoformat()}")
