"""Tests for dispatch and the candidate Surya Siddhanta solar model."""

from datetime import datetime, timedelta, timezone

import pytest
import swisseph as swe

from bengali_calendar.ingress import find_ingress
from bengali_calendar.solar_position import drik_solar_longitude, solar_longitude
from bengali_calendar.ss_solar_position import ss_sun_longitude

IST = timezone(timedelta(hours=5, minutes=30))


def jd_utc(year: int, month: int, day: int, hour: float = 0.0) -> float:
    return swe.julday(year, month, day, hour)


def angular_distance(a: float, b: float) -> float:
    """Shortest absolute angular difference in degrees."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


def test_default_solar_longitude_preserves_drik_behavior():
    jd = jd_utc(2026, 4, 14)
    assert solar_longitude(jd) == drik_solar_longitude(jd)


def test_methods_are_separately_selectable():
    jd = jd_utc(2026, 4, 14)
    assert solar_longitude(jd, method="suryasiddhanta") == ss_sun_longitude(jd)
    with pytest.raises(ValueError, match="Unknown calculation method"):
        solar_longitude(jd, method="unknown")


def test_ss_longitude_is_normalized_for_modern_dates():
    for day in range(1, 29):
        jd = jd_utc(2026, 2, day)
        longitude = ss_sun_longitude(jd)
        assert 0.0 <= longitude < 360.0


@pytest.mark.parametrize(
    ("target", "center"),
    [
        (0, datetime(2026, 4, 14, 9, 32, tzinfo=IST)),
        (90, datetime(2026, 7, 16, 23, 39, tzinfo=IST)),
        (180, datetime(2026, 10, 17, 19, 51, tzinfo=IST)),
    ],
)
def test_ss_ingress_solver_reaches_target(target, center):
    utc = center.astimezone(timezone.utc)
    mid = swe.julday(
        utc.year,
        utc.month,
        utc.day,
        utc.hour + utc.minute / 60.0 + utc.second / 3600.0,
    )
    jd = find_ingress(
        target,
        mid - 0.9,
        mid + 0.9,
        method="suryasiddhanta",
    )
    assert angular_distance(ss_sun_longitude(jd), target) < 1e-7


def test_drik_reference_ingress_test_is_unchanged_by_default():
    # The existing public test_reference_ingresses.py continues to exercise
    # find_ingress(...), with no method argument, as a Drik-only test.
    jd = jd_utc(2026, 4, 14, 3.0)
    assert angular_distance(solar_longitude(jd), drik_solar_longitude(jd)) == 0.0


def test_suryasiddhanta_calendar_uses_its_own_month_starts():
    from datetime import date

    from bengali_calendar.converter import month_starts_for_year

    drik_starts = {index: start for start, index in month_starts_for_year(2026, method="drik")}
    ss_starts = {index: start for start, index in month_starts_for_year(2026, method="suryasiddhanta")}

    assert drik_starts[6] == date(2026, 10, 18)
    assert ss_starts[6] == date(2026, 10, 19)


def test_suryasiddhanta_conversion_round_trips_around_month_boundaries():
    from datetime import timedelta

    from bengali_calendar.converter import (
        bengali_to_gregorian,
        gregorian_to_bengali,
        month_starts_for_year,
    )

    for start, _ in month_starts_for_year(2026, method="suryasiddhanta"):
        for gregorian in (start - timedelta(days=1), start, start + timedelta(days=1)):
            bengali = gregorian_to_bengali(gregorian, method="suryasiddhanta")
            assert bengali_to_gregorian(
                bengali.day,
                bengali.month_index,
                bengali.year,
                method="suryasiddhanta",
            ) == gregorian


def test_ss_lunar_longitude_and_elongation_are_normalized():
    from bengali_calendar.ss_solar_position import ss_elongation, ss_moon_longitude

    jd = jd_utc(2026, 9, 17, 0.0)
    assert 0.0 <= ss_moon_longitude(jd) < 360.0
    assert 0.0 <= ss_elongation(jd) < 360.0
