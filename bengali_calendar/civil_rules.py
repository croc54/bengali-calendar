from datetime import date, datetime, time, timedelta

from bengali_calendar.sunrise import sunrise
from bengali_calendar.tithi import sunrise_tithi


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

        return day + timedelta(days=2 if tithi_end < ingress else 1)

    return day + timedelta(days=1)


def month_start_for_ingress(
    ingress: datetime, sign: int, method: str = "drik"
) -> date:
    if ingress.tzinfo is None:
        raise ValueError("Ingress must be timezone-aware.")

    today_sunrise = sunrise(ingress.date())

    if today_sunrise < ingress:
        relevant_sunrise = today_sunrise
    else:
        relevant_sunrise = sunrise(ingress.date() - timedelta(days=1))

    tithi_end = None
    if (
        min(
            ingress - datetime.combine(
                ingress.date(), time.min, tzinfo=ingress.tzinfo
            ),
            datetime.combine(
                ingress.date() + timedelta(days=1),
                time.min,
                tzinfo=ingress.tzinfo,
            ) - ingress,
        )
        <= MIDNIGHT_WINDOW
        and sign not in (90, 270)
    ):
        _, tithi_end = sunrise_tithi(relevant_sunrise.date(), method=method)

    return month_start_date(
        ingress,
        relevant_sunrise,
        sign,
        tithi_end,
    )

