from datetime import timedelta

from bengali_calendar.converter import (
    bengali_to_gregorian,
    gregorian_to_bengali,
    month_starts_for_year,
)


def test_round_trip_around_every_month_boundary():
    starts = month_starts_for_year(2026)

    for start, _ in starts:
        for value in (
            start - timedelta(days=1),
            start,
            start + timedelta(days=1),
        ):
            bengali = gregorian_to_bengali(value)

            assert bengali_to_gregorian(
                bengali.day,
                bengali.month_index,
                bengali.year,
            ) == value


def test_month_day_resets_at_each_boundary():
    starts = month_starts_for_year(2026)

    for start, _ in starts:
        previous = gregorian_to_bengali(start - timedelta(days=1))
        current = gregorian_to_bengali(start)

        assert current.day == 1
        assert previous.month_index != current.month_index
