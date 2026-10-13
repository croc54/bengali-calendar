from datetime import datetime, timedelta, timezone

import pytest
import swisseph as swe

from bengali_calendar.ingress import find_ingress


IST = timezone(timedelta(hours=5, minutes=30))

# Online Jyotish, Kolkata 2026 Sankranti table.
# Published times have minute precision.
REFERENCE_INGRESSES = [
    (270, datetime(2026, 1, 14, 15, 7, tzinfo=IST)),
    (300, datetime(2026, 2, 13, 4, 9, tzinfo=IST)),
    (330, datetime(2026, 3, 15, 1, 3, tzinfo=IST)),
    (0, datetime(2026, 4, 14, 9, 32, tzinfo=IST)),
    (30, datetime(2026, 5, 15, 6, 22, tzinfo=IST)),
    (60, datetime(2026, 6, 15, 12, 53, tzinfo=IST)),
    (90, datetime(2026, 7, 16, 23, 39, tzinfo=IST)),
    (120, datetime(2026, 8, 17, 7, 58, tzinfo=IST)),
    (150, datetime(2026, 9, 17, 7, 52, tzinfo=IST)),
    (180, datetime(2026, 10, 17, 19, 51, tzinfo=IST)),
    (210, datetime(2026, 11, 16, 19, 43, tzinfo=IST)),
    (240, datetime(2026, 12, 16, 10, 25, tzinfo=IST)),
]


def julian_day(dt: datetime) -> float:
    utc = dt.astimezone(timezone.utc)
    hour = (
        utc.hour
        + utc.minute / 60
        + utc.second / 3600
        + utc.microsecond / 3_600_000_000
    )
    return swe.julday(utc.year, utc.month, utc.day, hour)


@pytest.mark.parametrize(("target", "expected"), REFERENCE_INGRESSES)
def test_ingress_matches_published_time(target, expected):
    expected_jd = julian_day(expected)
    actual_jd = find_ingress(
        target,
        expected_jd - 0.5,
        expected_jd + 0.5,
    )

    assert abs(actual_jd - expected_jd) * 86400 < 60

