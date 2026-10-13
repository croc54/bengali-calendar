import swisseph as swe

swe.set_sid_mode(swe.SIDM_LAHIRI)


def lunar_longitude(jd: float) -> float:
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
    position, _ = swe.calc_ut(jd, swe.MOON, flags)
    return position[0] % 360.0


if __name__ == "__main__":
    jd = swe.julday(2026, 4, 14, 0.0)
    print(f"JD: {jd:.6f}")
    print(f"Sidereal lunar longitude: {lunar_longitude(jd):.6f}°")
