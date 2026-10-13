from datetime import date, datetime, timedelta, timezone

import swisseph as swe


IST = timezone(timedelta(hours=5, minutes=30))
KOLKATA = (88.3639, 22.5726, 0.0)


def sunrise(date_local: date) -> datetime:
    jd = swe.julday(
        date_local.year,
        date_local.month,
        date_local.day,
        -5.5,
    )

    result, times = swe.rise_trans(
        jd,
        swe.SUN,
        swe.CALC_RISE,
        KOLKATA,
        atpress=0.0,
        attemp=0.0,
    )

    if result < 0:
        raise RuntimeError("Could not calculate sunrise.")

    utc = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
    instant = utc + timedelta(days=times[0] - 2451545.0)
    return instant.astimezone(IST)


if __name__ == "__main__":
    print(sunrise(date(2026, 4, 14)).isoformat())

