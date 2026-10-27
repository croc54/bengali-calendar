
from datetime import date, datetime, time, timedelta

from bengali_calendar.converter import INGRESS_DATES, _find_ingress
from bengali_calendar.civil_rules import (
    MIDNIGHT_WINDOW,
    month_start_for_ingress,
)
from bengali_calendar.solar_position import solar_longitude
from bengali_calendar.sunrise import IST, sunrise
from bengali_calendar.tithi import (
    julian_day_utc,
    jd_to_ist,
    sunrise_tithi,
)

CASES = [
    ("2024 Boishakh", 2024, 4, 14, 0),
    ("2024 Bhadro", 2024, 8, 17, 120),
    ("2024 Ashwin", 2024, 9, 17, 150),
    ("2026 Bhadro", 2026, 8, 17, 120),
    ("2026 Ashwin", 2026, 9, 17, 150),
    ("2025 Shraban control", 2025, 7, 16, 90),
]

def midnight_distance(instant):
    midnight = datetime.combine(
        instant.date(), time.min, tzinfo=instant.tzinfo
    )
    return min(
        instant - midnight,
        midnight + timedelta(days=1) - instant,
    )

print("TARGETED SOLAR INGRESS DIAGNOSTIC")
print("Times are Kolkata local time (IST).")
print("=" * 78)

for label, year, month, day, sign in CASES:
    ingress = _find_ingress(year, month, day, sign)
    longitude = solar_longitude(julian_day_utc(ingress))
    distance = midnight_distance(ingress)

    today_sunrise = sunrise(ingress.date())
    previous_sunrise = sunrise(ingress.date() - timedelta(days=1))
    relevant_sunrise = (
        today_sunrise if today_sunrise < ingress else previous_sunrise
    )

    tithi_number = None
    tithi_ending = None
    if distance <= MIDNIGHT_WINDOW and sign not in (90, 270):
        tithi_number, tithi_ending = sunrise_tithi(
            relevant_sunrise.date()
        )

    start = month_start_for_ingress(ingress, sign)

    print(f"\n{label} — {sign}° ingress")
    print(f"  Ingress IST:         {ingress.isoformat()}")
    print(f"  Solar longitude:     {longitude:.8f}°")
    print(f"  Distance to midnight:{distance}")
    print(f"  Previous sunrise:    {previous_sunrise.isoformat()}")
    print(f"  Ingress-date sunrise:{today_sunrise.isoformat()}")
    print(f"  Relevant sunrise:    {relevant_sunrise.isoformat()}")
    print(f"  Near-midnight rule:  {distance <= MIDNIGHT_WINDOW}")
    print(f"  Sunrise tithi:       {tithi_number}")
    print(
        "  Tithi ends IST:      "
        + (tithi_ending.isoformat() if tithi_ending else "not used")
    )
    print(f"  Assigned month start:{start.isoformat()}")
