
"""Diagnose Surya Siddhanta month-boundary mismatches.

Run from the repository root:
    uv run python .\diagnose_ss_boundaries.py
"""

from datetime import datetime, timedelta

from bengali_calendar.civil_rules import (
    MIDNIGHT_WINDOW,
    month_start_for_ingress,
)
from bengali_calendar.converter import _find_ingress
from bengali_calendar.sunrise import IST


EVENTS = [
    {
        "label": "Mesha / Boishakh",
        "year": 2024,
        "month": 4,
        "day": 14,
        "sign": 0,
        "reference": {
            "Surya Siddhanta": "15 April 2024",
            "WB government": "14 April 2024",
        },
    },
    {
        "label": "Simha / Bhadro",
        "year": 2026,
        "month": 8,
        "day": 17,
        "sign": 120,
        "reference": {
            "Surya Siddhanta": "18 August 2026",
            "WB government": "19 August 2026",
        },
    },
]


def midnight_distance(instant: datetime) -> timedelta:
    midnight = datetime.combine(instant.date(), datetime.min.time(),
                                tzinfo=instant.tzinfo)
    next_midnight = midnight + timedelta(days=1)
    return min(instant - midnight, next_midnight - instant)


def describe(ingress: datetime, sign: int) -> None:
    distance = midnight_distance(ingress)
    print(f"  Ingress:             {ingress:%Y-%m-%d %H:%M:%S %Z}")
    print(f"  Distance to midnight: {distance}")
    print(f"  Inside 24-min window: {distance <= MIDNIGHT_WINDOW}")

    start = month_start_for_ingress(ingress, sign)
    print(f"  Calculated month start: {start}")

    print("  Sensitivity to artificial time shifts:")
    for minutes in (-60, -30, -15, 15, 30, 60):
        shifted = ingress + timedelta(minutes=minutes)
        shifted_start = month_start_for_ingress(shifted, sign)
        print(
            f"    {minutes:+4d} min -> "
            f"{shifted:%Y-%m-%d %H:%M:%S} -> {shifted_start}"
        )


def main() -> None:
    for event in EVENTS:
        print("=" * 72)
        print(event["label"])
        print(f"Target sign: {event['sign']}°")
        print("Reference month starts:")
        for name, value in event["reference"].items():
            print(f"  {name}: {value}")

        # Search around the expected ingress date using the SS model.
        ingress = _find_ingress(
            event["year"],
            event["month"],
            event["day"],
            event["sign"],
            method="suryasiddhanta",
        )

        describe(ingress, event["sign"])

    print("=" * 72)
    print("Note: shifted times are sensitivity experiments, not predictions.")


if __name__ == "__main__":
    main()
