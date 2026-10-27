
import csv
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from bengali_calendar.converter import gregorian_to_bengali
from bengali_calendar.months import MONTHS

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

REFERENCES = {
    "government": DATA / "wb_govt_calendar_reference.csv",
    "modern": DATA / "modern.csv",
    "suryasiddhanta": DATA / "suryasiddhanta.csv",
}

DATE_REPORT = DATA / "calendar_date_comparison.csv"
START_REPORT = DATA / "calendar_month_start_comparison.csv"

def normalize(value):
    return re.sub(r"[^a-z]", "", value.lower().strip())

MONTH_INDEX = {normalize(name): i for i, name in enumerate(MONTHS)}

ALIASES = {
    "baisakh": 0, "baishakh": 0, "boishakh": 0,
    "jaistha": 1, "jyaistha": 1, "joishtho": 1,
    "asarh": 2, "asharh": 2, "ashar": 2,
    "srabon": 3, "shraban": 3, "shravana": 3,
    "bhadra": 4, "bhadro": 4,
    "ashwin": 5, "ashvin": 5,
    "kartika": 6,
    "agrahayan": 7, "agrohayon": 7, "ogrohayon": 7,
    "paush": 8, "poush": 8,
    "magha": 9,
    "phalgun": 10, "falgun": 10,
    "chaitra": 11,
}

def month_index(name):
    key = normalize(name)
    if key in MONTH_INDEX:
        return MONTH_INDEX[key]
    return ALIASES.get(key)

def load_reference(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    required = {"gregorian_date", "bengali_day", "bengali_month"}
    if not rows or not required.issubset(rows[0]):
        raise ValueError(f"Unexpected CSV schema: {path}")

    result = []
    for row in rows:
        d = date.fromisoformat(row["gregorian_date"].strip())
        name = row["bengali_month"].strip()
        idx = month_index(name)
        if idx is None:
            raise ValueError(
                f"Unrecognized Bengali month {name!r} in {path}, "
                f"date {d}. Add its spelling to ALIASES."
            )
        result.append({
            "date": d,
            "day": int(row["bengali_day"]),
            "month": name,
            "month_index": idx,
        })
    return result

cache = {}

def convert(d):
    if d not in cache:
        result = gregorian_to_bengali(d)
        cache[d] = {
            "day": result.day,
            "month": result.month_name,
            "month_index": result.month_index,
        }
    return cache[d]

def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

all_date_rows = []
all_start_rows = []
summary = Counter()
loaded = {}

for label, path in REFERENCES.items():
    reference = load_reference(path)
    loaded[label] = reference
    years = sorted({row["date"].year for row in reference})

    for row in reference:
        d = row["date"]
        actual = convert(d)
        day_match = row["day"] == actual["day"]
        month_match = row["month_index"] == actual["month_index"]
        status = "MATCH" if day_match and month_match else "MISMATCH"

        output = {
            "dataset": label,
            "gregorian_date": d.isoformat(),
            "reference_day": row["day"],
            "reference_month": row["month"],
            "converter_day": actual["day"],
            "converter_month": actual["month"],
            "day_match": day_match,
            "month_match": month_match,
            "status": status,
        }
        all_date_rows.append(output)

        if status != "MATCH":
            summary[(label, d.year, row["month"], "date")] += 1

    for year in years:
        starts = {}
        d = date(year, 1, 1)
        end = date(year + 1, 1, 1)

        while d < end:
            actual = convert(d)
            if actual["day"] == 1:
                starts[actual["month_index"]] = d
            d += timedelta(days=1)

        reference_starts = {}
        for row in reference:
            if row["date"].year == year and row["day"] == 1:
                reference_starts[row["month_index"]] = row["date"]

        for idx in sorted(set(starts) | set(reference_starts)):
            ref_date = reference_starts.get(idx)
            calc_date = starts.get(idx)

            if ref_date is None:
                status = "MISSING_REFERENCE_START"
            elif calc_date is None:
                status = "MISSING_CONVERTER_START"
            elif ref_date == calc_date:
                status = "MATCH"
            else:
                status = "MISMATCH"

            month_name = MONTHS[idx]
            all_start_rows.append({
                "dataset": label,
                "gregorian_year": year,
                "bengali_month": month_name,
                "reference_start": ref_date.isoformat() if ref_date else "",
                "converter_start": calc_date.isoformat() if calc_date else "",
                "difference_days": (
                    (calc_date - ref_date).days
                    if ref_date and calc_date else ""
                ),
                "status": status,
            })

            if status != "MATCH":
                summary[(label, year, month_name, "start")] += 1

write_csv(
    DATE_REPORT,
    all_date_rows,
    [
        "dataset", "gregorian_date",
        "reference_day", "reference_month",
        "converter_day", "converter_month",
        "day_match", "month_match", "status",
    ],
)

write_csv(
    START_REPORT,
    all_start_rows,
    [
        "dataset", "gregorian_year", "bengali_month",
        "reference_start", "converter_start",
        "difference_days", "status",
    ],
)

print("\nDATE COMPARISON")
for label in REFERENCES:
    rows = [r for r in all_date_rows if r["dataset"] == label]
    mismatches = [r for r in rows if r["status"] != "MATCH"]
    print(f"\n{label}: {len(rows) - len(mismatches)}/{len(rows)} match")
    for row in mismatches:
        print(
            f"  {row['gregorian_date']}: "
            f"reference {row['reference_day']} {row['reference_month']} | "
            f"converter {row['converter_day']} {row['converter_month']}"
        )

print("\nMONTH-START COMPARISON")
for label in REFERENCES:
    rows = [r for r in all_start_rows if r["dataset"] == label]
    counts = Counter(r["status"] for r in rows)
    print(f"\n{label}: {dict(counts)}")
    for row in rows:
        if row["status"] != "MATCH":
            print(
                f"  {row['gregorian_year']} {row['bengali_month']}: "
                f"reference={row['reference_start'] or 'missing'}, "
                f"converter={row['converter_start'] or 'missing'}, "
                f"difference={row['difference_days']}, "
                f"status={row['status']}"
            )

print("\nMISMATCH COUNTS BY YEAR AND BENGALI MONTH")
for (label, year, month, kind), count in sorted(summary.items()):
    print(f"  {label:14} {year} {month:12} {kind:5}: {count}")

print(f"\nDetailed date report:  {DATE_REPORT}")
print(f"Detailed start report: {START_REPORT}")



# Direct comparison: Government reference vs Surya Siddhanta reference

government = {r["date"]: r for r in loaded["government"]}
surya = {r["date"]: r for r in loaded["suryasiddhanta"]}

direct_dates = []
for d in sorted(set(government) | set(surya)):
    g = government.get(d)
    s = surya.get(d)

    same = (
        g is not None
        and s is not None
        and g["day"] == s["day"]
        and g["month_index"] == s["month_index"]
    )

    direct_dates.append({
        "gregorian_date": d.isoformat(),
        "government_date": (
            f'{g["day"]} {g["month"]}' if g else ""
        ),
        "surya_date": (
            f'{s["day"]} {s["month"]}' if s else ""
        ),
        "same_bengali_date": same,
    })

write_csv(
    DATA / "government_vs_suryasiddhanta_dates.csv",
    direct_dates,
    [
        "gregorian_date",
        "government_date",
        "surya_date",
        "same_bengali_date",
    ],
)

def reference_starts(rows):
    return {
        (r["date"].year, r["month_index"]): r["date"]
        for r in rows
        if r["day"] == 1
    }

gov_starts = reference_starts(loaded["government"])
surya_starts = reference_starts(loaded["suryasiddhanta"])

direct_starts = []
for key in sorted(set(gov_starts) | set(surya_starts)):
    year, idx = key
    g = gov_starts.get(key)
    s = surya_starts.get(key)

    direct_starts.append({
        "year": year,
        "bengali_month": MONTHS[idx],
        "government_start": g.isoformat() if g else "",
        "surya_start": s.isoformat() if s else "",
        "difference_days": (s - g).days if g and s else "",
        "same_start": g == s and g is not None,
    })

write_csv(
    DATA / "government_vs_suryasiddhanta_starts.csv",
    direct_starts,
    [
        "year",
        "bengali_month",
        "government_start",
        "surya_start",
        "difference_days",
        "same_start",
    ],
)

print("\nDIRECT GOVERNMENT vs SURYA SIDDHANTA COMPARISON")

different_dates = [r for r in direct_dates if not r["same_bengali_date"]]
print(f"Matching sampled dates: {len(direct_dates) - len(different_dates)}/{len(direct_dates)}")

for r in different_dates:
    print(
        f'  {r["gregorian_date"]}: '
        f'Government={r["government_date"] or "missing"}; '
        f'Surya={r["surya_date"] or "missing"}'
    )

different_starts = [r for r in direct_starts if not r["same_start"]]
print(f"\nMatching month starts: {len(direct_starts) - len(different_starts)}/{len(direct_starts)}")

for r in different_starts:
    print(
        f'  {r["year"]} {r["bengali_month"]}: '
        f'Government={r["government_start"] or "missing"}; '
        f'Surya={r["surya_start"] or "missing"}; '
        f'Surya minus Government={r["difference_days"]}'
    )

print("\nDirect comparison reports written:")
print(DATA / "government_vs_suryasiddhanta_dates.csv")
print(DATA / "government_vs_suryasiddhanta_starts.csv")
