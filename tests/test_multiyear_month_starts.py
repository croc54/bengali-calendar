
from datetime import date, datetime, timedelta

import pytest

from bengali_calendar.civil_rules import month_start_for_ingress
from bengali_calendar.ingress import find_ingress
from bengali_calendar.sunrise import IST
from bengali_calendar.solar_position import solar_longitude
from bengali_calendar.tithi import jd_to_ist, julian_day_utc


MONTH_STARTS_2026 = [
    (270, 1, 14, date(2026, 1, 15)),
    (300, 2, 13, date(2026, 2, 14)),
    (330, 3, 15, date(2026, 3, 16)),
    (0, 4, 14, date(2026, 4, 15)),
    (30, 5, 15, date(2026, 5, 16)),
    (60, 6, 15, date(2026, 6, 16)),
    (90, 7, 16, date(2026, 7, 17)),
    (120, 8, 17, date(2026, 8, 18)),
    (150, 9, 17, date(2026, 9, 18)),
    (180, 10, 17, date(2026, 10, 18)),
    (210, 11, 16, date(2026, 11, 17)),
    (240, 12, 16, date(2026, 12, 17)),
]


BOUNDARY_STARTS = [
    (2025, 4, 14, 0, date(2025, 4, 15)),
    (2026, 4, 14, 0, date(2026, 4, 15)),
    (2027, 4, 14, 0, date(2027, 4, 15)),
    (2028, 4, 13, 0, date(2028, 4, 14)),
    (2029, 4, 14, 0, date(2029, 4, 15)),
    (2025, 10, 17, 180, date(2025, 10, 18)),
    (2026, 10, 17, 180, date(2026, 10, 18)),
    (2027, 10, 18, 180, date(2027, 10, 19)),
    (2028, 10, 17, 180, date(2028, 10, 18)),
    (2029, 10, 17, 180, date(2029, 10, 18)),
]


def calculate_ingress(
    year: int, month: int, day: int, sign: int
) -> datetime:
    center = datetime(year, month, day, tzinfo=IST)
    start = julian_day_utc(center - timedelta(days=2))
    end = julian_day_utc(center + timedelta(days=2))
    step = 0.25

    jd = start
    previous = solar_longitude(jd)

    while jd < end:
        next_jd = min(jd + step, end)
        current = solar_longitude(next_jd)
        span = (current - previous) % 360.0
        offset = (sign - previous) % 360.0

        if 0.0 < span <= 2.0 and offset <= span:
            return jd_to_ist(
                find_ingress(sign, jd, next_jd)
            )

        jd = next_jd
        previous = current

    raise AssertionError(
        f"Could not find {sign}° ingress near {center.date()}"
    )


@pytest.mark.parametrize(
    "sign,month,day,expected",
    MONTH_STARTS_2026,
)
def test_all_2026_month_starts(sign, month, day, expected):
    ingress = calculate_ingress(2026, month, day, sign)
    assert month_start_for_ingress(ingress, sign) == expected


@pytest.mark.parametrize(
    "year,month,day,sign,expected",
    BOUNDARY_STARTS,
)
def test_april_and_october_boundaries(
    year, month, day, sign, expected
):
    ingress = calculate_ingress(year, month, day, sign)
    assert month_start_for_ingress(ingress, sign) == expected
