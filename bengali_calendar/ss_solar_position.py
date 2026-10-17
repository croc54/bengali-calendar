"""Solar longitude using a candidate Surya Siddhanta model.

This is a computational transcription of the candidate implementation
reviewed for this project, not yet a fully source-validated edition of every
Surya Siddhanta parameter. The manda epicycle interpolation follows SS 2.38;
the manda-phala follows SS 2.39, using modern trigonometric functions instead
of a tabulated sine table.
"""

from __future__ import annotations

import math

# Kali epoch: midnight on 18 February 3102 BCE at Ujjain, converted to UT.
# The epoch, civil-day count, and solar apogee are model parameters that still
# need independent verification against a chosen Surya Siddhanta recension.
_KALI_EPOCH_JD = 588465.5 - 75.7683 / 360.0
_CIVIL_DAYS = 1_577_917_828
_SUN_REVS = 4_320_000
_SUN_APOGEE_DEG = 77.333  # candidate value: 77 degrees 20 minutes


def _mean_longitude(elapsed_days: float, revolutions: int) -> float:
    """Return mean longitude from traditional revolution count and day count."""
    return (elapsed_days * revolutions / _CIVIL_DAYS * 360.0) % 360.0


def ss_sun_longitude(jd: float) -> float:
    """Return candidate Surya Siddhanta solar longitude in degrees.

    Args:
        jd: Julian day in UT.

    Returns:
        Longitude normalized to [0, 360).

    SS 2.38 gives the anomaly-dependent manda-epicycle circumference. SS 2.39
    forms the bhuja-phala as C * sin(K) / 360, then takes its inverse sine to
    obtain the signed manda-phala. Modern ``math.sin``/``math.asin`` replace
    the traditional tabulated sine operations in this initial implementation.
    """
    elapsed_days = jd - _KALI_EPOCH_JD
    mean_sun = _mean_longitude(elapsed_days, _SUN_REVS)
    anomaly = (mean_sun - _SUN_APOGEE_DEG) % 360.0

    sine_anomaly = math.sin(math.radians(anomaly))
    base_even = 14.0
    base_odd = 13.0 + 40.0 / 60.0
    circumference = base_even - (base_even - base_odd) * abs(sine_anomaly)

    # SS 2.39: bhuja-phala = rectified periphery * sine(bhuja) / 360.
    bhuja_phala = (circumference / 360.0) * sine_anomaly
    correction = math.degrees(math.asin(bhuja_phala))

    return (mean_sun - correction) % 360.0
