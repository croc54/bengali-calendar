import pytest

from bengali_calendar.months import (
    MONTHS,
    MONTHS_BENGALI,
    month_from_longitude,
)


@pytest.mark.parametrize(
    ("longitude", "expected"),
    [
        (0, 0),
        (29.999, 0),
        (30, 1),
        (60, 2),
        (90, 3),
        (120, 4),
        (150, 5),
        (180, 6),
        (210, 7),
        (240, 8),
        (270, 9),
        (300, 10),
        (330, 11),
        (359.999, 11),
    ],
)
def test_month_from_longitude(longitude, expected):
    assert month_from_longitude(longitude) == expected


@pytest.mark.parametrize("longitude", [-0.1, 360, 360.1])
def test_rejects_invalid_longitude(longitude):
    with pytest.raises(ValueError):
        month_from_longitude(longitude)


def test_month_names_have_twelve_entries():
    assert len(MONTHS) == 12
    assert len(MONTHS_BENGALI) == 12

