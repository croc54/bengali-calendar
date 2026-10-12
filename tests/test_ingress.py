
import pytest

from bengali_calendar.ingress import find_ingress
from bengali_calendar.solar_position import solar_longitude


def find_bracket(target, jd_start=2461040.5, days=370):
    previous_jd = jd_start
    previous_lon = solar_longitude(previous_jd)

    for day in range(1, days + 1):
        jd = jd_start + day
        lon = solar_longitude(jd)
        advance = (lon - previous_lon) % 360
        distance = (target - previous_lon) % 360

        if 0 < distance <= advance:
            return previous_jd, jd

        previous_jd, previous_lon = jd, lon

    raise AssertionError(f"No bracket found for {target}°")


@pytest.mark.parametrize("target", range(0, 360, 30))
def test_solar_ingress(target):
    start, end = find_bracket(target)
    jd = find_ingress(target, start, end)
    error = (solar_longitude(jd) - target + 180) % 360 - 180
    assert abs(error) < 1e-5


def test_april_2026_ingress():
    jd = find_ingress(0, 2461144.5, 2461145.5)
    assert jd == pytest.approx(2461144.66851329, abs=1e-7)


def test_start_endpoint():
    jd = 2461144.66851329
    target = solar_longitude(jd)
    assert find_ingress(target, jd, jd + 0.5) == jd


def test_end_endpoint():
    jd = 2461144.66851329
    target = solar_longitude(jd)
    assert find_ingress(target, jd - 0.5, jd) == jd


def test_rejects_invalid_target():
    with pytest.raises(ValueError):
        find_ingress(360, 2461144.5, 2461145.5)


def test_rejects_invalid_interval():
    with pytest.raises(ValueError):
        find_ingress(0, 2461145.5, 2461144.5)


def test_rejects_unbracketed_interval():
    with pytest.raises(ValueError):
        find_ingress(0, 2461145.0, 2461145.5)
