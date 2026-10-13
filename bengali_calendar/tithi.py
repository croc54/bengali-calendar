from scipy.optimize import brentq

from bengali_calendar.lunar_position import lunar_longitude
from bengali_calendar.solar_position import solar_longitude


def elongation(jd: float) -> float:
    return (lunar_longitude(jd) - solar_longitude(jd)) % 360.0


def tithi_from_elongation(angle: float) -> int:
    if not 0.0 <= angle < 360.0:
        raise ValueError("Elongation must be in [0, 360).")

    return int(angle // 12.0) + 1


def tithi_number(jd: float) -> int:
    return tithi_from_elongation(elongation(jd))


def tithi_end(jd: float) -> float:
    start = elongation(jd)
    offset = 12.0 - start % 12.0

    def f(current_jd: float) -> float:
        advance = (elongation(current_jd) - start) % 360.0
        return advance - offset

    return brentq(f, jd, jd + 2.0, xtol=1e-10)


if __name__ == "__main__":
    import swisseph as swe

    jd = swe.julday(2026, 4, 14, 0.0)
    end = tithi_end(jd)

    print(f"Tithi: {tithi_number(jd)}")
    print(f"Tithi ends at JD: {end:.8f}")
    print(f"Duration from test instant: {(end - jd) * 24:.3f} hours")
