from datetime import datetime, timedelta, timezone

import swisseph as swe

from bengali_calendar.ingress import find_ingress


IST = timezone(timedelta(hours=5, minutes=30))

REFERENCES = [
    (270, 2026, 1, 14, 15, 7),
    (300, 2026, 2, 13, 4, 9),
    (330, 2026, 3, 15, 1, 3),
    (0, 2026, 4, 14, 9, 32),
    (30, 2026, 5, 15, 6, 22),
    (60, 2026, 6, 15, 12, 53),
    (90, 2026, 7, 16, 23, 39),
    (120, 2026, 8, 17, 7, 58),
    (150, 2026, 9, 17, 7, 52),
    (180, 2026, 10, 17, 19, 51),
    (210, 2026, 11, 16, 19, 43),
    (240, 2026, 12, 16, 10, 25),
]


def to_jd(dt):
    utc = dt.astimezone(timezone.utc)
    hour = utc.hour + utc.minute / 60 + utc.second / 3600
    return swe.julday(utc.year, utc.month, utc.day, hour)


def from_jd(jd):
    epoch = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
    return (epoch + timedelta(days=jd - 2451545.0)).astimezone(IST)


print("Ingress       Published IST      Calculated IST     Difference")
print("-" * 67)

for sign, year, month, day, hour, minute in REFERENCES:
    reference = datetime(year, month, day, hour, minute, tzinfo=IST)
    jd = to_jd(reference)
    actual = from_jd(find_ingress(sign, jd - 0.5, jd + 0.5))
    difference = (actual - reference).total_seconds()

    print(
        f"{sign:>3}°           {reference:%d %b %H:%M}          "
        f"{actual:%d %b %H:%M:%S}      {difference:+.1f}s"
    )

