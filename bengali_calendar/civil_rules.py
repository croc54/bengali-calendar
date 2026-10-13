from datetime import date, datetime, time, timedelta


MIDNIGHT_WINDOW = timedelta(minutes=24)


def month_start_date(
    ingress: datetime,
    sunrise: datetime,
    sign: int,
    tithi_end: datetime | None = None,
) -> date:
    if ingress.tzinfo is None or sunrise.tzinfo is None:
        raise ValueError("Ingress and sunrise must be timezone-aware.")

    if ingress.utcoffset() != sunrise.utcoffset():
        raise ValueError("Ingress and sunrise must use the same UTC offset.")

    if not timedelta(0) < ingress - sunrise <= timedelta(days=1):
        raise ValueError("Sunrise must be within 24 hours before ingress.")

    if sign not in range(0, 360, 30):
        raise ValueError("Sign must be a multiple of 30°.")

    day = ingress.date()
    midnight = datetime.combine(day, time.min, tzinfo=ingress.tzinfo)
    distance = min(
        ingress - midnight,
        midnight + timedelta(days=1) - ingress,
    )

    if distance <= MIDNIGHT_WINDOW:
        if sign == 90:
            return day + timedelta(days=1)

        if sign == 270:
            return day + timedelta(days=2)

        if tithi_end is None:
            raise ValueError("Tithi ending time is required near midnight.")

        if tithi_end.tzinfo is None:
            raise ValueError("Tithi ending time must be timezone-aware.")

        if tithi_end < sunrise:
            raise ValueError("Tithi ending time cannot precede sunrise.")

        if tithi_end < ingress:
            return day + timedelta(days=2)

        return day + timedelta(days=1)

    if sunrise.date() == day:
        return day + timedelta(days=1)

    return day + timedelta(days=2)

