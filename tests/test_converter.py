
from datetime import date

import pytest

from bengali_calendar.converter import (
    bengali_to_gregorian,
    gregorian_to_bengali,
    month_starts_for_year,
)
from bengali_calendar.months import MONTHS


@pytest.mark.parametrize(
    "gregorian,day,month,year",
    [
        (date(2025, 4, 13), 30, "Chaitra", 1431),
        (date(2025, 4, 14), 31, "Chaitra", 1431),
        (date(2025, 4, 15), 1, "Boishakh", 1432),
        (date(2026, 4, 14), 30, "Chaitra", 1432),
        (date(2026, 4, 15), 1, "Boishakh", 1433),
        (date(2026, 5, 16), 1, "Joishtho", 1433),
        (date(2026, 10, 18), 1, "Kartik", 1433),
        (date(2027, 4, 14), 30, "Chaitra", 1433),
        (date(2027, 4, 15), 1, "Boishakh", 1434),
        (date(2028, 4, 13), 30, "Chaitra", 1434),
        (date(2028, 4, 14), 1, "Boishakh", 1435),
    ],
)
def test_gregorian_to_bengali(gregorian, day, month, year):
    result = gregorian_to_bengali(gregorian)

    assert result.day == day
    assert result.month_name == month
    assert result.year == year


@pytest.mark.parametrize(
    "day,month,year,expected",
    [
        (30, "Chaitra", 1431, date(2025, 4, 13)),
        (31, "Chaitra", 1431, date(2025, 4, 14)),
        (1, "Boishakh", 1432, date(2025, 4, 15)),
        (30, "Chaitra", 1432, date(2026, 4, 14)),
        (1, "Boishakh", 1433, date(2026, 4, 15)),
        (1, "Joishtho", 1433, date(2026, 5, 16)),
        (1, "Kartik", 1433, date(2026, 10, 18)),
        (1, "Boishakh", 1435, date(2028, 4, 14)),
        (1, 0, 1433, date(2026, 4, 15)),
    ],
)
def test_bengali_to_gregorian(day, month, year, expected):
    assert bengali_to_gregorian(day, month, year) == expected


@pytest.mark.parametrize(
    "value",
    [
        date(2025, 1, 1),
        date(2025, 4, 13),
        date(2025, 4, 14),
        date(2025, 4, 15),
        date(2026, 1, 14),
        date(2026, 7, 17),
        date(2026, 12, 31),
        date(2027, 4, 15),
        date(2028, 2, 29),
        date(2028, 4, 14),
    ],
)
def test_round_trip(value):
    bengali = gregorian_to_bengali(value)

    assert bengali_to_gregorian(
        bengali.day, bengali.month_index, bengali.year
    ) == value


@pytest.mark.parametrize(
    "day,month,year",
    [
        (0, "Boishakh", 1433),
        (40, "Boishakh", 1433),
        (1, "Unknown", 1433),
        (1, 12, 1433),
    ],
)
def test_invalid_bengali_dates(day, month, year):
    with pytest.raises(ValueError):
        bengali_to_gregorian(day, month, year)


def test_all_month_names_are_available():
    assert len(MONTHS) == 12
    assert len(month_starts_for_year(2026)) == 12
