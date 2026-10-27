"""Compare Drik and candidate SS conversions against checked-in date tables.

Run from the repository root:
    python compare_methods_to_reference.py

This is a diagnostic comparison, not proof that a reference table implements a
historically faithful Surya Siddhanta calculation.
"""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from bengali_calendar.converter import gregorian_to_bengali

ROOT = Path(__file__).resolve().parent
REFERENCE_FILES = (
    "modern.csv",
    "suryasiddhanta.csv",
    "wb_govt_calendar_reference.csv",
)
METHODS = ("drik", "suryasiddhanta")


def read_reference(path: Path) -> list[dict[str, str]]:
    # The checked-in reference files start with a blank line; skip it without
    # changing the source reference files themselves.
    with path.open(encoding="utf-8-sig", newline="") as handle:
        lines = (line for line in handle if line.strip())
        return list(csv.DictReader(lines))


def main() -> None:
    detail_rows: list[dict[str, str | int | bool]] = []
    summary: list[tuple[str, str, int, int]] = []

    for reference_file in REFERENCE_FILES:
        reference_rows = read_reference(ROOT / "data" / reference_file)
        for method in METHODS:
            matches = 0
            for row in reference_rows:
                gregorian = date.fromisoformat(row["gregorian_date"])
                actual = gregorian_to_bengali(gregorian, method=method)
                expected_day = int(row["bengali_day"])
                expected_month = row["bengali_month"]
                matched = (
                    actual.day == expected_day
                    and actual.month_name == expected_month
                )
                matches += int(matched)
                detail_rows.append({
                    "reference_file": reference_file,
                    "method": method,
                    "gregorian_date": gregorian.isoformat(),
                    "reference_bengali_day": expected_day,
                    "reference_bengali_month": expected_month,
                    "calculated_bengali_day": actual.day,
                    "calculated_bengali_month": actual.month_name,
                    "matched": matched,
                })
            summary.append((reference_file, method, matches, len(reference_rows)))

    output = ROOT / "data" / "method_reference_comparison.csv"
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=detail_rows[0].keys())
        writer.writeheader()
        writer.writerows(detail_rows)

    print("Reference table                         Method           Matches")
    print("-" * 70)
    for filename, method, matches, total in summary:
        print(f"{filename:<40} {method:<16} {matches:>2}/{total}")
    print(f"\nDetailed rows written to {output.relative_to(ROOT)}")
    print("SS mode uses the SS solar and lunar models for tithi boundaries.")
    print("Sunrise is still calculated for Kolkata using the existing sunrise routine.")
    for filename in ("suryasiddhanta.csv", "wb_govt_calendar_reference.csv"):
        mismatches = [
            row for row in detail_rows
            if row["reference_file"] == filename
            and row["method"] == "suryasiddhanta"
            and not row["matched"]
        ]
        print(f"\nSS mismatches against {filename}:")
        if not mismatches:
            print("  none")
        for row in mismatches:
            print(
                f"  {row['gregorian_date']}: reference="
                f"{row['reference_bengali_day']} {row['reference_bengali_month']}; "
                f"calculated={row['calculated_bengali_day']} "
                f"{row['calculated_bengali_month']}"
            )


if __name__ == "__main__":
    main()
