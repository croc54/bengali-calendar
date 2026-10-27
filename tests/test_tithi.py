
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

from datetime import date, timedelta

from bengali_calendar.tithi import sunrise_tithi
from bengali_calendar.sunrise import IST


def test_sunrise_tithi_returns_number_and_aware_end():
    number, ending = sunrise_tithi(date(2026, 4, 14))

    assert 1 <= number <= 30
    assert ending.tzinfo == IST
    assert ending.date() >= date(2026, 4, 14)


def test_sunrise_tithi_end_is_after_sunrise():
    from bengali_calendar.sunrise import sunrise

    day = date(2026, 4, 14)
    _, ending = sunrise_tithi(day)

    assert ending > sunrise(day)
    assert ending.utcoffset() == timedelta(hours=5, minutes=30)



def test_ss_tithi_end_advances_to_next_tithi():
    jd = swe.julday(2026, 9, 17, 0.0)
    method = "suryasiddhanta"
    end = tithi_end(jd, method=method)

    assert jd < end < jd + 2.0
    assert tithi_number(end - 1e-5, method=method) == tithi_number(jd, method=method)
    assert tithi_number(end + 1e-5, method=method) != tithi_number(jd, method=method)


def test_ss_sunrise_tithi_uses_ss_tithi_boundaries():
    day = date(2026, 9, 17)
    _, drik_end = sunrise_tithi(day, method="drik")
    number, ss_end = sunrise_tithi(day, method="suryasiddhanta")

    assert 1 <= number <= 30
    assert ss_end.tzinfo == IST
    assert abs((ss_end - drik_end).total_seconds()) > 60


def test_tithi_rejects_unknown_method():
    jd = swe.julday(2026, 9, 17, 0.0)
    with pytest.raises(ValueError, match="Unknown calculation method"):
        tithi_number(jd, method="unknown")
