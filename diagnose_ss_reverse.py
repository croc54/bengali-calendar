
"""Reverse-check Surya Siddhanta ingress calculations.

Run from the repository root:
    uv run python diagnose_ss_reverse.py
"""

from datetime import datetime, timedelta, timezone
import math

from scipy.optimize import brentq

from bengali_calendar.ss_solar_position import ss_sun_longitude
from bengali_calendar.sunrise import IST

UTC = timezone.utc
JD_UNIX_EPOCH = 2440587.5
SECONDS_PER_DAY = 86400.0


def datetime_to_jd(dt: datetime) -> float:
    return dt.astimezone(UTC).timestamp() / SECONDS_PER_DAY + JD_UNIX_EPOCH


def jd_to_datetime(jd: float) -> datetime:
    seconds = (jd - JD_UNIX_EPOCH) * SECONDS_PER_DAY
    return datetime.fromtimestamp(seconds, UTC).astimezone(IST)


def angular_error(longitude: float, target: float) -> float:
    """Signed shortest angular difference, in degrees."""
    return (longitude - target + 180.0) % 360.0 - 180.0


def longitude_at(dt: datetime) -> float:
    return ss_sun_longitude(datetime_to_jd(dt))


def find_ingress(near: datetime, target: float) -> datetime:
    """Find the target-sign crossing within two days of the supplied time."""
    center = datetime_to_jd(near)
    left, right = center - 2.0, center + 2.0

    def residual(jd: float) -> float:
        return angular_error(ss_sun_longitude(jd), target)

    root = brentq(residual, left, right, xtol=1e-12)
    return jd_to_datetime(root)


def report(label: str, target: float, reference: datetime) -> None:
    jd = datetime_to_jd(reference)
    longitude = ss_sun_longitude(jd)
    error = angular_error(longitude, target)

    # Estimate the local solar angular speed numerically.
    dt = timedelta(minutes=1)
    before = longitude_at(reference - dt)
    after = longitude_at(reference + dt)
    speed_deg_per_day = (
        angular_error(after, before) / (2.0 / 1440.0)
    )

    time_error_minutes = (
        error / speed_deg_per_day * 1440.0
        if speed_deg_per_day else float("nan")
    )

    calculated = find_ingress(reference, target)
    root_error = angular_error(longitude_at(calculated), target)

    print(f"\n{label}")
    print(f"  Reference timestamp:       {reference:%Y-%m-%d %H:%M:%S %Z}")
    print(f"  Target longitude:          {target:.6f}°")
    print(f"  Model longitude there:     {longitude:.10f}°")
    print(f"  Angular residual:          {error:+.10f}°")
    print(f"  Equivalent time residual:  {time_error_minutes:+.6f} minutes")
    print(f"  Model ingress timestamp:   {calculated:%Y-%m-%d %H:%M:%S %Z}")
    print(f"  Root longitude residual:   {root_error:+.12g}°")


def main() -> None:
    # These dates locate the disputed ingress events.
    # Their timestamps are calculated by our model, not independent references.
    events = [
        ("Mesha / Boishakh 2024", 0.0,
         datetime(2024, 4, 14, 0, 0, tzinfo=IST)),
        ("Simha / Bhadro 2026", 120.0,
         datetime(2026, 8, 18, 0, 0, tzinfo=IST)),
        ("Kanya / Ashwin 2026", 150.0,
         datetime(2026, 9, 18, 0, 0, tzinfo=IST)),
    ]

    print("NUMERICAL ROOT CHECKS")
    print("=" * 72)
    for label, target, near in events:
        ingress = find_ingress(near, target)
        report(label, target, ingress)

    # Independent published timestamp from Ponjika.com:
    # Previous solar ingress: 17 Sep 2026, 23:48:04 IST.
    print("\nPUBLISHED REFERENCE CHECK")
    print("=" * 72)
    report(
        "Ponjika.com: September 2026 ingress",
        150.0,
        datetime(2026, 9, 17, 23, 48, 4, tzinfo=IST),
    )


if __name__ == "__main__":
    main()
