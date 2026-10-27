

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from functools import lru_cache

from bengali_calendar.civil_rules import month_start_for_ingress
from bengali_calendar.ingress import find_ingress
from bengali_calendar.months import MONTHS, MONTHS_BENGALI
from bengali_calendar.solar_position import METHODS, solar_longitude
from bengali_calendar.sunrise import IST
from bengali_calendar.tithi import jd_to_ist, julian_day_utc


INGRESS_DATES = (
    (1, 14, 270),
    (2, 13, 300),
    (3, 15, 330),
    (4, 14, 0),
    (5, 15, 30),
    (6, 15, 60),
    (7, 16, 90),
    (8, 17, 120),
    (9, 17, 150),
    (10, 17, 180),
    (11, 16, 210),
    (12, 16, 240),
)


@dataclass(frozen=True)
class BengaliDate:
    day: int
    month_index: int
    year: int

    @property
    def month_name(self) -> str:
        return MONTHS[self.month_index]

    @property
    def month_name_bengali(self) -> str:
        return MONTHS_BENGALI[self.month_index]


def _find_ingress(
    year: int, month: int, day: int, sign: int, method: str = "drik"
) -> datetime:
    center = datetime(year, month, day, 12, tzinfo=IST)
    jd = julian_day_utc(center - timedelta(days=3))
    end = julian_day_utc(center + timedelta(days=3))
    previous = solar_longitude(jd, method=method)

    while jd < end:
        next_jd = min(jd + 0.25, end)
        current = solar_longitude(next_jd, method=method)
        span = (current - previous) % 360.0
        offset = (sign - previous) % 360.0

        if 0.0 < span <= 2.0 and offset <= span:
            return jd_to_ist(find_ingress(sign, jd, next_jd, method=method))

        jd = next_jd
        previous = current

    raise RuntimeError(
        f"Could not find {sign}° ingress near "
        f"{year}-{month:02d}-{day:02d}"
    )


@lru_cache(maxsize=64)
def month_starts_for_year(
    year: int, method: str = "drik"
) -> tuple[tuple[date, int], ...]:
    starts = []

    for month, day, sign in INGRESS_DATES:
        ingress = _find_ingress(year, month, day, sign, method=method)
        start = month_start_for_ingress(ingress, sign, method=method)
        starts.append((start, sign // 30))

    return tuple(sorted(starts))


def _starts_near_bengali_year(
    year: int, method: str = "drik"
) -> tuple[tuple[date, int], ...]:
    starts = (
        month_starts_for_year(year + 593, method=method)
        + month_starts_for_year(year + 594, method=method)
    )
    return tuple(sorted(starts))


def gregorian_to_bengali(
    value: date, method: str = "drik"
) -> BengaliDate:
    if method not in METHODS:
        raise ValueError(
            f"Unknown calculation method {method!r}; choose from {', '.join(METHODS)}."
        )

    starts = (
        month_starts_for_year(value.year - 1, method=method)
        + month_starts_for_year(value.year, method=method)
    )
    previous_starts = [item for item in starts if item[0] <= value]

    if not previous_starts:
        raise ValueError(f"Cannot determine Bengali date for {value}")

    month_start, month_index = max(previous_starts)

    boishakh_starts = [
        start
        for start, index in starts
        if index == 0 and start <= value
    ]
    if not boishakh_starts:
        raise ValueError(f"Cannot determine Bangabda year for {value}")

    bangabda_year = max(boishakh_starts).year - 593

    return BengaliDate(
        day=(value - month_start).days + 1,
        month_index=month_index,
        year=bangabda_year,
    )


def bengali_to_gregorian(
    day: int,
    month: str | int,
    year: int,
    method: str = "drik",
) -> date:
    if method not in METHODS:
        raise ValueError(
            f"Unknown calculation method {method!r}; choose from {', '.join(METHODS)}."
        )

    if isinstance(month, str):
        try:
            month_index = MONTHS.index(month.title())
        except ValueError:
            raise ValueError(f"Unknown Bengali month: {month}") from None
    elif isinstance(month, int) and not isinstance(month, bool):
        month_index = month
    else:
        raise ValueError("Month must be an English name or index.")

    if month_index not in range(12):
        raise ValueError("Month index must be between 0 and 11.")

    if not isinstance(year, int) or isinstance(year, bool):
        raise ValueError("Bengali year must be an integer.")

    if not isinstance(day, int) or isinstance(day, bool):
        raise ValueError("Day must be an integer.")

    starts = _starts_near_bengali_year(year, method=method)
    boishakh_starts = [
        start
        for start, index in starts
        if index == 0 and start.year == year + 593
    ]

    if not boishakh_starts:
        raise ValueError(f"Cannot determine start of Bangabda {year}.")

    year_start = boishakh_starts[0]
    next_year_starts = [
        start
        for start, index in starts
        if index == 0 and start > year_start
    ]

    if not next_year_starts:
        raise ValueError(f"Cannot determine end of Bangabda {year}.")

    year_end = next_year_starts[0]
    month_starts = [
        start
        for start, index in starts
        if year_start <= start < year_end and index == month_index
    ]

    if len(month_starts) != 1:
        raise ValueError(
            f"Cannot determine {MONTHS[month_index]} in Bangabda {year}."
        )

    month_start = month_starts[0]
    following_starts = [start for start, _ in starts if start > month_start]

    if not following_starts:
        raise ValueError("Cannot determine the next month boundary.")

    month_end = following_starts[0]
    result = month_start + timedelta(days=day - 1)

    if day < 1 or result >= month_end:
        raise ValueError(
            f"Invalid day {day} for {MONTHS[month_index]} {year}."
        )

    return result


if __name__ == "__main__":
    for value in (
        date(2025, 4, 13),
        date(2025, 4, 14),
        date(2025, 4, 15),
        date(2026, 4, 14),
        date(2026, 4, 15),
        date(2028, 4, 13),
        date(2028, 4, 14),
    ):
        result = gregorian_to_bengali(value)
        print(
            f"{value} -> {result.day} {result.month_name} "
            f"{result.year} ({result.day} "
            f"{result.month_name_bengali} {result.year})"
        )

