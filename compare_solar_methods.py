"""Compare 2026 Drik and candidate SS solar ingress timestamps.

Run from the repository root after copying the package changes:
    python compare_solar_methods.py

The published timestamps below are the existing Drik regression anchors in
 tests/test_reference_ingresses.py. This script compares calculation methods;
it does not treat the Drik timestamps as an SS reference.
"""

from __future__ import annotations

import csv
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import swisseph as swe

from bengali_calendar.ingress import find_ingress
from bengali_calendar.solar_position import solar_longitude
from bengali_calendar.converter import month_starts_for_year

IST = timezone(timedelta(hours=5, minutes=30))
# Existing Drik test anchors, Kolkata local time, rounded to minutes.
INGRESSES = [
    (270, datetime(2026, 1, 14, 15, 7, tzinfo=IST), date(2026, 1, 15)),
    (300, datetime(2026, 2, 13, 4, 9, tzinfo=IST), date(2026, 2, 14)),
    (330, datetime(2026, 3, 15, 1, 3, tzinfo=IST), date(2026, 3, 16)),
    (0, datetime(2026, 4, 14, 9, 32, tzinfo=IST), date(2026, 4, 15)),
    (30, datetime(2026, 5, 15, 6, 22, tzinfo=IST), date(2026, 5, 16)),
    (60, datetime(2026, 6, 15, 12, 53, tzinfo=IST), date(2026, 6, 16)),
    (90, datetime(2026, 7, 16, 23, 39, tzinfo=IST), date(2026, 7, 17)),
    (120, datetime(2026, 8, 17, 7, 58, tzinfo=IST), date(2026, 8, 18)),
    (150, datetime(2026, 9, 17, 7, 52, tzinfo=IST), date(2026, 9, 18)),
    (180, datetime(2026, 10, 17, 19, 51, tzinfo=IST), date(2026, 10, 18)),
    (210, datetime(2026, 11, 16, 19, 43, tzinfo=IST), date(2026, 11, 17)),
    (240, datetime(2026, 12, 16, 10, 25, tzinfo=IST), date(2026, 12, 17)),
]
MIDNIGHT_WINDOW_MINUTES = 24


def to_jd(dt: datetime) -> float:
    utc = dt.astimezone(timezone.utc)
    hour = utc.hour + utc.minute / 60 + utc.second / 3600 + utc.microsecond / 3_600_000_000
    return swe.julday(utc.year, utc.month, utc.day, hour)


def from_jd(jd: float) -> datetime:
    year, month, day, hour = swe.revjul(jd, swe.GREG_CAL)
    utc = datetime(year, month, day, tzinfo=timezone.utc) + timedelta(hours=hour)
    return utc.astimezone(IST)


def ingress_for(target: int, anchor: datetime, method: str) -> datetime:
    center = to_jd(anchor)
    # 0.9 d in either direction keeps total solar motion below 2 degrees,
    # while covering the observed <16 h method differences in this sample.
    jd = find_ingress(target, center - 0.9, center + 0.9, method=method)
    return from_jd(jd)


def distance_to_nearest_midnight_minutes(dt: datetime) -> float:
    midnight = datetime.combine(dt.date(), time.min, tzinfo=dt.tzinfo)
    next_midnight = midnight + timedelta(days=1)
    return min((dt - midnight).total_seconds(), (next_midnight - dt).total_seconds()) / 60


def main() -> None:
    output = Path("data/ss_drik_ingress_comparison_2026.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    month_start_by_method = {
        method: {index: start for start, index in month_starts_for_year(2026, method=method)}
        for method in ("drik", "suryasiddhanta")
    }
    rows = []
    for sign, drik_anchor, expected_start in INGRESSES:
        drik = ingress_for(sign, drik_anchor, "drik")
        ss = ingress_for(sign, drik_anchor, "suryasiddhanta")
        drik_start = month_start_by_method["drik"][sign // 30]
        ss_start = month_start_by_method["suryasiddhanta"][sign // 30]
        status = (
            "hybrid: this boundary uses the current Drik tithi end"
            if distance_to_nearest_midnight_minutes(ss) <= MIDNIGHT_WINDOW_MINUTES
            and sign not in (90, 270)
            else "candidate SS solar model + existing civil rules"
        )
        rows.append({
            "sign_degrees": sign,
            "drik_ingress_ist": drik.isoformat(timespec="seconds"),
            "ss_candidate_ingress_ist": ss.isoformat(timespec="seconds"),
            "ss_minus_drik_hours": round((ss - drik).total_seconds() / 3600, 3),
            "drik_month_start": drik_start.isoformat(),
            "ss_candidate_month_start": ss_start.isoformat(),
            "date_comparison": (
                "same" if ss_start == drik_start else "different"
            ),
            "assignment_note": status,
        })
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {output}")
    print("sign  Drik ingress (IST)       SS candidate (IST)     delta(h)  Drik start   SS start")
    for row in rows:
        print(
            f"{int(row['sign_degrees']):>3}  {row['drik_ingress_ist'][:16]}  "
            f"{row['ss_candidate_ingress_ist'][:16]}  "
            f"{row['ss_minus_drik_hours']:+7.3f}  "
            f"{row['drik_month_start']}  "
            f"{row['ss_candidate_month_start']}"
        )


if __name__ == "__main__":
    main()
