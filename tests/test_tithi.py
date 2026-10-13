import pytest
import swisseph as swe

from bengali_calendar.tithi import (
    elongation,
    tithi_end,
    tithi_from_elongation,
    tithi_number,
)


@pytest.mark.parametrize(
    ("angle", "expected"),
    [
        (0, 1),
        (11.999, 1),
        (12, 2),
        (348, 30),
        (359.999, 30),
    ],
)
def test_tithi_from_elongation(angle, expected):
    assert tithi_from_elongation(angle) == expected


@pytest.mark.parametrize("angle", [-0.1, 360])
def test_rejects_invalid_elongation(angle):
    with pytest.raises(ValueError):
        tithi_from_elongation(angle)


def test_tithi_ending_advances_to_next_tithi():
    jd = swe.julday(2026, 4, 14, 0.0)
    end = tithi_end(jd)

    assert end > jd
    assert (end - jd) < 2.0
    assert tithi_number(end - 1e-5) == tithi_number(jd)
    assert tithi_number(end + 1e-5) != tithi_number(jd)


def test_elongation_is_in_range():
    jd = swe.julday(2026, 4, 14, 0.0)
    assert 0 <= elongation(jd) < 360

