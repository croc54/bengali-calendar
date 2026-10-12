
import pytest

from bengali_calendar.ingress import find_ingress
from bengali_calendar.solar_position import solar_longitude


def test_april_2026_ingress():
    jd = find_ingress(0, 2461144.5, 2461145.5)
    assert jd == pytest.approx(2461144.66851329, abs=1e-7)
    assert solar_longitude(jd) < 1e-5 or solar_longitude(jd) > 360 - 1e-5


def test_rejects_invalid_target():
    with pytest.raises(ValueError):
        find_ingress(360, 2461144.5, 2461145.5)


def test_rejects_invalid_interval():
    with pytest.raises(ValueError):
        find_ingress(0, 2461145.5, 2461144.5)


def test_rejects_unbracketed_interval():
    with pytest.raises(ValueError):
        find_ingress(0, 2461145.0, 2461145.5)
