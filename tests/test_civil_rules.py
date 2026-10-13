from datetime import date, datetime, timedelta, timezone

import pytest

from bengali_calendar.civil_rules import month_start_date


IST = timezone(timedelta(hours=5, minutes=30))


def dt(day, hour, minute=0):
    return datetime(2026, 7, day, hour, minute, tzinfo=IST)


def test_ingress_after_sunrise():
    assert month_start_date(
        dt(16, 10), dt(16, 5, 30), 120
    ) == date(2026, 7, 17)


def test_ingress_after_midnight():
    assert month_start_date(
        dt(17, 1), dt(16, 5, 30), 120
    ) == date(2026, 7, 19)


def test_midnight_exception_tithi_continues():
    assert month_start_date(
        dt(17, 0, 10), dt(16, 5, 30), 120,
        tithi_end=dt(17, 0, 20),
    ) == date(2026, 7, 18)


def test_midnight_exception_tithi_ends_first():
    assert month_start_date(
        dt(17, 0, 10), dt(16, 5, 30), 120,
        tithi_end=dt(17, 0, 5),
    ) == date(2026, 7, 19)


@pytest.mark.parametrize(
    ("sign", "expected"),
    [
        (90, date(2026, 7, 18)),
        (270, date(2026, 7, 19)),
    ],
)
def test_karka_and_makara_overrides(sign, expected):
    assert month_start_date(
        dt(17, 0, 10), dt(16, 5, 30), sign
    ) == expected


def test_requires_tithi_near_midnight():
    with pytest.raises(ValueError):
        month_start_date(dt(17, 0, 10), dt(16, 5, 30), 120)


def test_rejects_naive_datetimes():
    with pytest.raises(ValueError):
        month_start_date(
            datetime(2026, 7, 16, 10),
            datetime(2026, 7, 16, 5),
            120,
        )


def test_rejects_sunrise_after_ingress():
    with pytest.raises(ValueError):
        month_start_date(dt(16, 5), dt(16, 6), 120)

def test_rejects_sunrise_too_old():
    with pytest.raises(ValueError):
        month_start_date(
            dt(17, 10), dt(15, 5, 30), 120
        )


def test_requires_aware_tithi_end():
    with pytest.raises(ValueError):
        month_start_date(
            dt(17, 0, 10),
            dt(16, 5, 30),
            120,
            tithi_end=datetime(2026, 7, 17, 0, 20),
        )


def test_exactly_24_minutes_before_midnight():
    assert month_start_date(
        dt(16, 23, 36),
        dt(16, 5, 30),
        120,
        tithi_end=dt(16, 23, 40),
    ) == date(2026, 7, 17)

def test_rejects_tithi_ending_before_sunrise():
    with pytest.raises(ValueError):
        month_start_date(
            dt(17, 0, 10),
            dt(16, 5, 30),
            120,
            tithi_end=dt(16, 5, 0),
        )

from datetime import date

from bengali_calendar.civil_rules import month_start_for_ingress
from bengali_calendar.sunrise import IST


def test_month_start_for_ordinary_ingress():
    ingress = datetime(2026, 4, 14, 9, 32, tzinfo=IST)

    assert month_start_for_ingress(ingress, 0) == date(2026, 4, 15)


def test_month_start_for_ingress_after_midnight():
    ingress = datetime(2026, 3, 15, 1, 3, tzinfo=IST)

    assert month_start_for_ingress(ingress, 330) == date(2026, 3, 17)


def test_karka_override_near_midnight():
    ingress = datetime(2026, 7, 17, 0, 10, tzinfo=IST)

    assert month_start_for_ingress(ingress, 90) == date(2026, 7, 18)


def test_makara_override_near_midnight():
    ingress = datetime(2026, 1, 15, 0, 10, tzinfo=IST)

    assert month_start_for_ingress(ingress, 270) == date(2026, 1, 17)
