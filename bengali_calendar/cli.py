
import argparse
from datetime import date

from bengali_calendar.converter import (
    bengali_to_gregorian,
    gregorian_to_bengali,
    month_starts_for_year,
)
from bengali_calendar.months import MONTHS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bangla-calendar",
        description="Convert dates between the Gregorian and Bengali calendars.",
        epilog=(
            "Examples:\n"
            "  bangla-calendar to-bengali 2026-10-14\n"
            "  bangla-calendar to-gregorian 27 Ashwin 1433\n"
            "  bangla-calendar month-start 2027\n"
            "  bangla-calendar --method drik month-start 2027\n"
            "  bangla-calendar --method suryasiddhanta month-start 2027\n"
            "  bangla-calendar --method suryasiddhanta to-bengali 2026-10-14"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--method",
        choices=("drik", "suryasiddhanta"),
        default="drik",
        help="Calculation method (default: drik).",
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
        metavar="COMMAND",
    )

    to_bengali = commands.add_parser(
        "to-bengali",
        help="Convert a Gregorian date to a Bengali date.",
        description="Convert YYYY-MM-DD to the Bengali calendar.",
    )
    to_bengali.add_argument("date", help="Gregorian date (YYYY-MM-DD).")

    to_gregorian = commands.add_parser(
        "to-gregorian",
        help="Convert a Bengali date to a Gregorian date.",
        description="Convert DAY MONTH YEAR to the Gregorian calendar.",
    )
    to_gregorian.add_argument("day", type=int, help="Bengali day.")
    to_gregorian.add_argument(
        "month",
        help="Bengali month name in English, or index 0-11.",
    )
    to_gregorian.add_argument("year", type=int, help="Bangabda year.")

    month_start = commands.add_parser(
        "month-start",
        help="List Bengali month starts in a Gregorian year.",
        description=(
            "Show the Gregorian dates on which Bengali months begin "
            "during a Gregorian calendar year."
        ),
    )
    month_start.add_argument(
        "year",
        type=int,
        help="Gregorian year.",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "to-bengali":
            gregorian_date = date.fromisoformat(args.date)
            result = gregorian_to_bengali(
                gregorian_date,
                method=args.method,
            )

            print(
                f"{gregorian_date.isoformat()} -> "
                f"{result.day} {result.month_name} {result.year} "
                f"({result.day} {result.month_name_bengali} "
                f"{result.year})"
            )

        elif args.command == "to-gregorian":
            month = args.month
            if month.isdecimal():
                month = int(month)

            result = bengali_to_gregorian(
                args.day,
                month,
                args.year,
                method=args.method,
            )

            print(
                f"{args.day} {args.month} {args.year} -> "
                f"{result.isoformat()}"
            )

        elif args.command == "month-start":
            print(
                f"Bengali month starts during {args.year} "
                f"({args.method}):"
            )

            for start, index in month_starts_for_year(
                args.year,
                method=args.method,
            ):
                result = gregorian_to_bengali(
                    start,
                    method=args.method,
                )

                print(
                    f"{start:%Y-%m-%d}  =  "
                    f"1 {MONTHS[index]} {result.year}"
                )

    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
