from datetime import date, timedelta

from bengali_calendar.sunrise import IST, sunrise


def test_kolkata_sunrise_matches_reference():
    result = sunrise(date(2026, 4, 14))

    assert result.date() == date(2026, 4, 14)
    assert result.utcoffset() == timedelta(hours=5, minutes=30)

    reference = result.replace(hour=5, minute=17, second=0, microsecond=0)
    assert abs((result - reference).total_seconds()) < 60


def test_sunrise_is_chronological():
    first = sunrise(date(2026, 4, 14))
    second = sunrise(date(2026, 4, 15))

    assert first < second
    assert first.tzinfo == IST
    assert second.tzinfo == IST

