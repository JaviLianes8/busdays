from __future__ import annotations

from collections.abc import Iterator
from datetime import date

import pytest

from busdays import Calendar, Roll
from busdays._cli import main


def test_rejected_nonbusiness_date_does_not_appear_in_error() -> None:
    private_day = date(2197, 7, 23)
    calendar = Calendar(holidays=[private_day])
    with pytest.raises(ValueError, match="not a business day") as failure:
        calendar.roll(private_day, Roll.RAISE)
    assert private_day.isoformat() not in str(failure.value)


def test_cli_rejected_nonbusiness_date_does_not_appear_in_stderr(
    capsys: pytest.CaptureFixture[str],
) -> None:
    private_date = "2197-07-23"
    assert main(["roll", private_date, "raise", "--holiday", private_date]) == 2
    output = capsys.readouterr()
    assert output.out == ""
    assert "not a business day" in output.err
    assert private_date not in output.err


@pytest.mark.parametrize("method", ["first_business_day", "last_business_day"])
def test_invalid_month_year_diagnostics_do_not_repeat_input(method: str) -> None:
    with pytest.raises(ValueError, match="year") as failure:
        getattr(Calendar(), method)(18831, 7)
    assert "18831" not in str(failure.value)


@pytest.mark.parametrize("method", ["first_business_day", "last_business_day"])
def test_closed_month_errors_do_not_repeat_the_request(method: str) -> None:
    private_year = 2076
    private_month = 5
    holidays = [date(private_year, private_month, day) for day in range(1, 32)]
    with pytest.raises(ValueError, match="has no business day") as failure:
        getattr(Calendar(holidays=holidays), method)(private_year, private_month)
    assert str(private_year) not in str(failure.value)
    assert f"{private_year}-{private_month:02d}" not in str(failure.value)


class UnreliableClass:
    def __getattribute__(self, name: str) -> object:
        if name == "__class__":
            raise AssertionError("this branch does not ask an iterable for its class")
        return super().__getattribute__(name)


class HolidayRecords(UnreliableClass):
    def __iter__(self) -> Iterator[date]:
        yield date(2026, 1, 5)


class WeekendRecords(UnreliableClass):
    def __iter__(self) -> Iterator[int]:
        yield 4
        yield 5


def test_holiday_iterables_only_need_the_iteration_protocol() -> None:
    assert Calendar(holidays=HolidayRecords()).holidays == (date(2026, 1, 5),)


def test_weekend_iterables_only_need_the_iteration_protocol() -> None:
    assert Calendar(weekend=WeekendRecords()).weekend == (4, 5)


@pytest.mark.parametrize("method", ["first_business_day", "last_business_day"])
@pytest.mark.parametrize(
    ("year", "month", "rejected"),
    [
        (10**60, 5, 10**60),
        (-(10**60), 5, -(10**60)),
        (2026, 10**60, 10**60),
        (2026, -(10**60), -(10**60)),
    ],
    ids=["positive-year", "negative-year", "positive-month", "negative-month"],
)
def test_huge_month_components_raise_overflow_without_echo(
    method: str, year: int, month: int, rejected: int
) -> None:
    with pytest.raises(OverflowError) as failure:
        getattr(Calendar(), method)(year, month)
    assert type(failure.value) is OverflowError
    assert str(failure.value) == "year or month exceeds the supported integer range"
    assert str(rejected) not in str(failure.value)
