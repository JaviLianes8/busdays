"""Command line tool: business-day arithmetic on ISO dates."""

from __future__ import annotations

import argparse
import errno
import io
import os
import re
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

from busdays import __version__
from busdays._arguments import Parser
from busdays._calendar import Calendar
from busdays._holiday_io import parse_date, read_holidays
from busdays._roll import Roll, parse_roll


def _count(text: str) -> int:
    if not re.fullmatch(r"[+-]?[0-9]+", text):
        raise argparse.ArgumentTypeError("not a whole number")
    digits = text.lstrip("+-").lstrip("0") or "0"
    # Any larger offset necessarily leaves the supported date range.
    if len(digits) > 7:
        raise argparse.ArgumentTypeError("the result falls outside years 1 to 9999")
    return int(("-" if text.startswith("-") else "") + digits)


def _roll(text: str) -> Roll:
    try:
        return parse_roll(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from None


def _weekend(text: str) -> tuple[int, ...]:
    if not re.fullmatch(r"([0-6](,[0-6])*)?", text):
        raise argparse.ArgumentTypeError("weekend must be weekday numbers like 5,6")
    return tuple(int(part) for part in text.split(",") if part)


def _common() -> Parser:
    common = Parser(add_help=False)
    week = common.add_mutually_exclusive_group()
    week.add_argument("--weekend", type=_weekend, help="days off, Monday=0 (default: 5,6)")
    week.add_argument("--weekmask", help='working days, "1111100" or "Sun Mon Tue Wed Thu"')
    common.add_argument(
        "--holidays", type=Path, action="append", default=[], help="file of ISO dates, one per line"
    )
    common.add_argument(
        "--holiday", type=parse_date, action="append", default=[], help="one ISO date"
    )
    return common


def _parser() -> argparse.ArgumentParser:
    parser = Parser(
        prog="busdays",
        description="Business-day arithmetic. At most 4096 arguments; use files for large sets.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
    common = [_common()]
    add = commands.add_parser("add", parents=common, help="add N business days to DATE")
    add.add_argument("date", type=parse_date)
    add.add_argument("n", type=_count)
    add.add_argument("--roll", type=_roll, help="roll DATE first (following, preceding, ...)")
    count = commands.add_parser("count", parents=common, help="count business days in [A, B)")
    count.add_argument("a", type=parse_date)
    count.add_argument("b", type=parse_date)
    adjust = commands.add_parser("roll", parents=common, help="move DATE to a business day")
    adjust.add_argument("date", type=parse_date)
    adjust.add_argument("convention", type=_roll, nargs="?", default=Roll.FOLLOWING)
    check = commands.add_parser("is", parents=common, help="exit 0 if DATE is a business day")
    check.add_argument("date", type=parse_date)
    listing = commands.add_parser("list", parents=common, help="list business days in [A, B)")
    listing.add_argument("a", type=parse_date)
    listing.add_argument("b", type=parse_date)
    return parser


def _calendar(args: argparse.Namespace) -> Calendar:
    holidays = [*args.holiday, *read_holidays(args.holidays)]
    if args.weekmask is not None:
        return Calendar.from_weekmask(args.weekmask, holidays)
    return Calendar((5, 6) if args.weekend is None else args.weekend, holidays)


def _answer(args: argparse.Namespace) -> tuple[Iterable[object], int]:
    calendar = _calendar(args)
    if args.command == "add":
        return [calendar.add_business_days(args.date, args.n, roll=args.roll)], 0
    if args.command == "count":
        return [calendar.business_days_between(args.a, args.b)], 0
    if args.command == "roll":
        return [calendar.roll(args.date, args.convention)], 0
    if args.command == "is":
        working = calendar.is_business_day(args.date)
        return ["yes" if working else "no"], 0 if working else 1
    return calendar.business_days(args.a, args.b), 0


def _discard_stdout() -> None:
    try:
        descriptor = sys.stdout.fileno()
    except (AttributeError, io.UnsupportedOperation, ValueError):
        sys.stdout = io.StringIO()
    else:
        # Keep interpreter shutdown from flushing the broken pipe a second time.
        with open(os.devnull, "wb") as sink:
            os.dup2(sink.fileno(), descriptor)


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the console script and module."""
    parser = _parser()
    arguments = sys.argv[1:] if argv is None else argv
    # Bound argparse's repeated-option copying before it starts parsing.
    if len(arguments) > 4096:
        parser.error("expected at most 4096 arguments; use holiday files for large sets")
    try:
        try:
            args = parser.parse_args(arguments)
        except SystemExit as error:
            if error.code == 0:
                sys.stdout.flush()
            raise
        try:
            lines, code = _answer(args)
        except (ValueError, OverflowError, OSError) as error:
            print(f"busdays: error: {error}", file=sys.stderr)
            return 2
        for line in lines:
            print(line)
        sys.stdout.flush()
    except OSError as error:
        # Windows may report EINVAL instead of EPIPE for a closed reader.
        if not isinstance(error, BrokenPipeError) and error.errno != errno.EINVAL:
            raise
        _discard_stdout()
        return 1
    return code
