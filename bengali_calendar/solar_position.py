"""Solar longitude providers for the Bengali calendar."""

from __future__ import annotations

import swisseph as swe

from bengali_calendar.ss_solar_position import ss_sun_longitude

swe.set_sid_mode(swe.SIDM_LAHIRI)

METHODS = ("drik", "suryasiddhanta")


def drik_solar_longitude(jd: float) -> float:
    """Return Lahiri sidereal solar longitude from Swiss Ephemeris."""
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
    position, _ = swe.calc_ut(jd, swe.SUN, flags)
    return position[0] % 360.0


def solar_longitude(jd: float, method: str = "drik") -> float:
    """Return solar longitude using the selected model.

    ``method`` defaults to ``"drik"`` for backward compatibility. The
    ``"suryasiddhanta"`` branch is an experimental solar-model comparison.
    """
    if method == "drik":
        return drik_solar_longitude(jd)
    if method == "suryasiddhanta":
        return ss_sun_longitude(jd)
    raise ValueError(
        f"Unknown calculation method {method!r}; choose from {', '.join(METHODS)}."
    )


if __name__ == "__main__":
    jd = swe.julday(2026, 4, 14, 0.0)
    print(f"JD: {jd:.6f}")
    print(f"Drik sidereal solar longitude: {solar_longitude(jd):.6f}°")
    print(
        "Surya Siddhanta candidate solar longitude: "
        f"{solar_longitude(jd, method='suryasiddhanta'):.6f}°"
    )
