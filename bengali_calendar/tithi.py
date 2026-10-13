from datetime import date, datetime, timedelta, timezone

import swisseph as swe
from scipy.optimize import brentq

from bengali_calendar.lunar_position import lunar_longitude
from bengali_calendar.solar_position import solar_longitude
from bengali_calendar.sunrise import IST, sunrise


def elongation(jd: float) -> float:
    return (lunar_longitude(jd) - solar_longitude(jd)) % 360.0


def tithi_from_elongation(angle: float) -> int:
    if not 0.0 <= angle < 360.0:
        raise ValueError("Elongation must be in [0, 360).")

    return int(angle // 12.0) + 1


def tithi_number(jd: float) -> int:
    return tithi_from_elongation(elongation(jd))


def tithi_end(jd: float) -> float:
    start = elongation(jd)
    offset = 12.0 - start % 12.0

    def f(current_jd: float) -> float:
        advance = (elongation(current_jd) - start) % 360.0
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


def sunrise_tithi(date_local: date) -> tuple[int, datetime]:
    sunrise_time = sunrise(date_local)
    jd = julian_day_utc(sunrise_time)
    return tithi_number(jd), jd_to_ist(tithi_end(jd))


if __name__ == "__main__":
    day = date(2026, 4, 14)
    number, ending = sunrise_tithi(day)
    print(f"Date: {day}")
    print(f"Sunrise: {sunrise(day).isoformat()}")
    print(f"Tithi at sunrise: {number}")
    print(f"Tithi ends: {ending.isoformat()}")

