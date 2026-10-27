"""Calibrate a constant offset to the Surya Siddhanta solar longitude.

Run from the repository root:
    uv run python .\\sweep_ss_offset.py

Positive offset means adding degrees to the SS solar longitude, making a given
solar ingress occur earlier. This is a diagnostic/calibration experiment, not
an assertion that a traditional bija correction is a constant longitude offset.

Safety checks:
* The untouched converter must reproduce the known 69/72 government-reference
  baseline before any patch is installed.
* Applying a zero-degree offset must leave every converted date unchanged.
* A deliberately large test offset must change at least one result, or the
  script stops rather than reporting a meaningless sweep.
"""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from types import ModuleType
from typing import Any

import bengali_calendar.converter as converter
import bengali_calendar.ss_solar_position as ss_solar_position

REFERENCE = Path("data/wb_govt_calendar_reference.csv")
METHOD = "suryasiddhanta"
EXPECTED_BASELINE_MATCHES = 69

# This is changed for each trial by the wrapper below.
OFFSET_DEG = 0.0
_ORIGINAL_SS_SUN_LONGITUDE = ss_solar_position.ss_sun_longitude


@dataclass(frozen=True)
class ReferenceRow:
    gregorian_date: date
    bengali_day: int
    bengali_month: str


def _normalise_month(value: Any) -> str:
    return str(value).strip().casefold()


def _find_column(headers: list[str], candidates: tuple[str, ...], label: str) -> str:
    by_normalised_name = {header.strip().casefold(): header for header in headers}
    for candidate in candidates:
        if candidate.casefold() in by_normalised_name:
            return by_normalised_name[candidate.casefold()]
    raise ValueError(
        f"Could not identify the {label} column in {REFERENCE}.\n"
        f"Found columns: {headers}\n"
        f"Tried: {', '.join(candidates)}"
    )


def load_reference() -> list[ReferenceRow]:
    with REFERENCE.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        date_col = _find_column(
            headers,
            ("gregorian_date", "gregorian", "gregorian_day", "date"),
            "Gregorian date",
        )
        day_col = _find_column(
            headers,
            ("bengali_day", "bangla_day", "expected_day", "day"),
            "Bengali day",
        )
        month_col = _find_column(
            headers,
            ("bengali_month", "bengali_month_name", "bangla_month", "expected_month", "month"),
            "Bengali month",
        )
        result = []
        for line_number, row in enumerate(reader, start=2):
            try:
                result.append(
                    ReferenceRow(
                        gregorian_date=date.fromisoformat(row[date_col].strip()),
                        bengali_day=int(row[day_col]),
                        bengali_month=_normalise_month(row[month_col]),
                    )
                )
            except (AttributeError, KeyError, TypeError, ValueError) as exc:
                raise ValueError(
                    f"Invalid reference row at CSV line {line_number}: {row}\n{exc}"
                ) from exc
    if not result:
        raise ValueError(f"No reference rows found in {REFERENCE}")
    return result


def _converted_parts(gregorian_date: date) -> tuple[int, str]:
    converted = converter.gregorian_to_bengali(gregorian_date, method=METHOD)
    try:
        return int(converted.day), _normalise_month(converted.month_name)
    except AttributeError as exc:
        raise TypeError(
            "gregorian_to_bengali() did not return an object with .day and "
            ".month_name, which this diagnostic expects. Got: "
            f"{type(converted).__name__}: {converted!r}"
        ) from exc


def clear_project_caches() -> list[str]:
    """Clear lru_cache/@cache results so each offset recomputes month starts.

    The converter caches month_starts_for_year(). Without clearing that cache,
    changing the solar-longitude function has no effect on years whose month
    starts were computed during the baseline run. Clear cache wrappers in all
    loaded project modules before every evaluation.
    """
    cleared: list[str] = []
    seen: set[int] = set()
    for module in tuple(sys.modules.values()):
        if not isinstance(module, ModuleType):
            continue
        if not getattr(module, "__name__", "").startswith("bengali_calendar"):
            continue
        for name, value in tuple(vars(module).items()):
            cache_clear = getattr(value, "cache_clear", None)
            if callable(cache_clear) and id(value) not in seen:
                cache_clear()
                seen.add(id(value))
                cleared.append(f"{module.__name__}.{name}")
    return cleared


def evaluate(rows: list[ReferenceRow]) -> tuple[int, list[tuple[date, str, str]], tuple[tuple[int, str], ...]]:
    global OFFSET_DEG
    clear_project_caches()
    matches = 0
    mismatches: list[tuple[date, str, str]] = []
    snapshot: list[tuple[int, str]] = []

    for row in rows:
        actual_day, actual_month = _converted_parts(row.gregorian_date)
        snapshot.append((actual_day, actual_month))
        if actual_day == row.bengali_day and actual_month == row.bengali_month:
            matches += 1
        else:
            mismatches.append(
                (
                    row.gregorian_date,
                    f"{row.bengali_day} {row.bengali_month}",
                    f"{actual_day} {actual_month}",
                )
            )
    return matches, mismatches, tuple(snapshot)


def _shifted_ss_sun_longitude(jd: float, *args: Any, **kwargs: Any) -> float:
    longitude = _ORIGINAL_SS_SUN_LONGITUDE(jd, *args, **kwargs)
    return (longitude + OFFSET_DEG) % 360.0


def patch_all_imported_references() -> list[tuple[ModuleType, str, Any]]:
    """Replace direct imports/aliases of ss_sun_longitude without reloading modules.

    Modules such as ingress.py may have executed ``from ... import
    ss_sun_longitude`` before this script starts. Patching only the defining
    module would leave such aliases pointing at the unshifted function.
    """
    saved: list[tuple[ModuleType, str, Any]] = []
    for module in tuple(sys.modules.values()):
        if not isinstance(module, ModuleType):
            continue
        if not getattr(module, "__name__", "").startswith("bengali_calendar"):
            continue
        namespace = vars(module)
        for name, value in tuple(namespace.items()):
            if value is _ORIGINAL_SS_SUN_LONGITUDE:
                saved.append((module, name, value))
                setattr(module, name, _shifted_ss_sun_longitude)
    if not saved:
        raise RuntimeError(
            "Could not find any loaded reference to ss_sun_longitude; "
            "no offset was installed. Check the package/module names."
        )
    return saved


def restore_references(saved: list[tuple[ModuleType, str, Any]]) -> None:
    for module, name, original in saved:
        setattr(module, name, original)


def sweep(
    rows: list[ReferenceRow], start: float, stop: float, step: float
) -> list[tuple[int, float]]:
    global OFFSET_DEG
    count = round((stop - start) / step)
    results: list[tuple[int, float]] = []
    for index in range(count + 1):
        OFFSET_DEG = round(start + index * step, 9)
        matches, _, _ = evaluate(rows)
        results.append((matches, OFFSET_DEG))
    return results


def show_best(
    rows: list[ReferenceRow], results: list[tuple[int, float]], label: str
) -> list[float]:
    best_matches = max(matches for matches, _ in results)
    best_offsets = sorted(
        offset for matches, offset in results if matches == best_matches
    )

    print(f"\n{label}")
    print("-" * 72)
    print(f"Best match count: {best_matches}/{len(rows)}")
    print(f"Offsets achieving this count: {len(best_offsets)}")
    print(f"Smallest best offset: {best_offsets[0]:+.6f}°")
    print(f"Largest best offset:  {best_offsets[-1]:+.6f}°")
    print("\nTop results:")
    ranked = sorted(results, key=lambda item: (-item[0], abs(item[1]), item[1]))
    for matches, offset in ranked[:15]:
        print(f"  {offset:+.6f}°  {matches}/{len(rows)} matches")

    chosen = best_offsets[(len(best_offsets) - 1) // 2]
    global OFFSET_DEG
    OFFSET_DEG = chosen
    matches, mismatches, _ = evaluate(rows)
    print(f"\nMismatches at {chosen:+.6f}° ({matches}/{len(rows)}):")
    for gregorian_date, expected, actual in mismatches:
        print(f"  {gregorian_date}: reference={expected}; calculated={actual}")
    return best_offsets


def main() -> None:
    global OFFSET_DEG
    rows = load_reference()
    print(f"Reference: {REFERENCE}")
    print(f"Rows: {len(rows)}")
    print(f"Method: {METHOD}")
    print("Offset target: Surya Siddhanta solar longitude only")

    # First establish the real, unpatched baseline.
    OFFSET_DEG = 0.0
    baseline_matches, _, baseline_snapshot = evaluate(rows)
    print(f"Unpatched baseline: {baseline_matches}/{len(rows)}")
    if len(rows) == 72 and baseline_matches != EXPECTED_BASELINE_MATCHES:
        raise SystemExit(
            "STOP: the unpatched result does not reproduce the known 69/72 "
            f"baseline (got {baseline_matches}/72). Do not trust this sweep; "
            "check that the reference CSV and working tree match the baseline."
        )

    saved = patch_all_imported_references()
    try:
        OFFSET_DEG = 0.0
        zero_matches, _, zero_snapshot = evaluate(rows)
        if zero_snapshot != baseline_snapshot or zero_matches != baseline_matches:
            raise SystemExit(
                "STOP: zero-degree patched output differs from the unpatched "
                "baseline. The patch point changes behavior even at zero offset."
            )
        print(f"Zero-offset validation: PASS ({zero_matches}/{len(rows)}; all rows unchanged)")
        print(f"Function references wrapped: {len(saved)}")
        print("Project caches: cleared before each evaluation")

        OFFSET_DEG = 0.5
        _, _, plus_probe = evaluate(rows)
        OFFSET_DEG = -0.5
        _, _, minus_probe = evaluate(rows)
        if plus_probe == baseline_snapshot and minus_probe == baseline_snapshot:
            raise SystemExit(
                "STOP: +/-0.5° offsets changed no converted dates. The patched "
                "function is not affecting the conversion path, so a sweep "
                "would be meaningless."
            )
        print("Offset-effect validation: PASS (at least one probe changes output)")

        coarse = sweep(rows, -1.0, 1.0, 0.05)
        coarse_best_offsets = show_best(
            rows, coarse, "COARSE SWEEP: -1.0° to +1.0°, step 0.05°"
        )
        refine_start = max(-1.0, min(coarse_best_offsets) - 0.05)
        refine_stop = min(1.0, max(coarse_best_offsets) + 0.05)
        refined = sweep(rows, refine_start, refine_stop, 0.005)
        show_best(rows, refined, "REFINED SWEEP: step 0.005° (about 7.2 minutes of solar motion)")
        print(
            "\nInterpretation: this identifies a constant offset that best fits "
            "this reference table. It does not establish that the offset is a "
            "traditional Surya Siddhanta bija correction."
        )
    finally:
        OFFSET_DEG = 0.0
        restore_references(saved)


if __name__ == "__main__":
    main()
