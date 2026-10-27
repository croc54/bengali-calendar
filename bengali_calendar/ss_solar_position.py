"""Candidate Surya Siddhanta solar and lunar longitude calculations.

The solar and lunar manda corrections follow the candidate implementation
reviewed for this project (SS 2.38–2.39), using modern trigonometric
functions rather than a traditional sine table. The constants and their
application have not yet been independently validated against a specified
printed recension, so these functions remain experimental.
"""

from __future__ import annotations

import math

# Kali epoch: midnight on 18 February 3102 BCE at Ujjain, converted to UT.
_KALI_EPOCH_JD = 588465.5 - 75.7683 / 360.0
_CIVIL_DAYS = 1_577_917_828

_SUN_REVS = 4_320_000
_SUN_APOGEE_DEG = 77.333  # candidate value: 77 degrees 20 minutes

_MOON_REVS = 57_753_336
_MOON_APOGEE_REVS = 488_219
_MOON_APOGEE_AT_EPOCH = 90.0


def _mean_longitude(elapsed_days: float, revolutions: int) -> float:
    """Return mean longitude from traditional revolution and day counts."""
    return (elapsed_days * revolutions / _CIVIL_DAYS * 360.0) % 360.0


def _manda_corrected_longitude(
    mean_longitude: float,
    anomaly: float,
    circumference_even: float,
    circumference_odd: float,
) -> float:
    """Apply the candidate anomaly-dependent manda correction."""
    sine_anomaly = math.sin(math.radians(anomaly))
    circumference = circumference_even - (
        circumference_even - circumference_odd
    ) * abs(sine_anomaly)
    bhuja_phala = (circumference / 360.0) * sine_anomaly
    correction = math.degrees(math.asin(bhuja_phala))
    return (mean_longitude - correction) % 360.0


def ss_sun_longitude(jd: float) -> float:
    """Return candidate Surya Siddhanta solar longitude in degrees [0, 360)."""
    elapsed_days = jd - _KALI_EPOCH_JD
    mean_sun = _mean_longitude(elapsed_days, _SUN_REVS)
    anomaly = (mean_sun - _SUN_APOGEE_DEG) % 360.0
    return _manda_corrected_longitude(
        mean_sun,
        anomaly,
        circumference_even=14.0,
        circumference_odd=13.0 + 40.0 / 60.0,
    )


def ss_moon_longitude(jd: float) -> float:
    """Return candidate Surya Siddhanta lunar longitude in degrees [0, 360)."""
    elapsed_days = jd - _KALI_EPOCH_JD
    mean_moon = _mean_longitude(elapsed_days, _MOON_REVS)
    moon_apogee = (
        _mean_longitude(elapsed_days, _MOON_APOGEE_REVS)
        + _MOON_APOGEE_AT_EPOCH
    ) % 360.0
    anomaly = (mean_moon - moon_apogee) % 360.0
    return _manda_corrected_longitude(
        mean_moon,
        anomaly,
        circumference_even=32.0,
        circumference_odd=31.0 + 40.0 / 60.0,
    )


def ss_elongation(jd: float) -> float:
    """Return SS lunar elongation (Moon minus Sun), in [0, 360) degrees."""
    return (ss_moon_longitude(jd) - ss_sun_longitude(jd)) % 360.0
