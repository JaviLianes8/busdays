from __future__ import annotations

import errno
import io
import pickle
from collections.abc import Iterator
from datetime import date
from typing import cast

import pytest

from busdays import Calendar, Roll
from busdays._cli import main


class UnreliableDate(date):
    def toordinal(self) -> int:
        return date(2026, 1, 3).toordinal()


class UnreliableMask(str):
    def __iter__(self) -> Iterator[str]:
        return iter("0000000")


class PrivateClass:
    def __getattribute__(self, name: str) -> object:
        if name == "__class__":
            raise RuntimeError("private class callback")
        return super().__getattribute__(name)


def test_native_date_fields_are_used_in_all_calendar_roles() -> None:
    friday = UnreliableDate(2026, 1, 2)
    monday = date(2026, 1, 5)
    calendar = Calendar()
    assert calendar.is_business_day(friday)
    assert calendar.add_business_days(friday, 1) == monday
    assert calendar.prev_business_day(friday) == date(2026, 1, 1)
    assert calendar.business_days_between(friday, monday) == 1
    assert list(calendar.business_days(friday, monday)) == [date(2026, 1, 2)]
    assert calendar.roll(friday) == date(2026, 1, 2)
    assert Calendar(holidays=[friday]).holidays == (date(2026, 1, 2),)


def test_zero_offset_returns_an_ordinary_date_without_changing_its_value() -> None:
    start = UnreliableDate(2026, 1, 2)
    actual = Calendar().add_business_days(start, 0)
    assert type(actual) is date
    assert actual == date(2026, 1, 2)


def test_bit_mask_uses_the_string_contents_not_its_iteration() -> None:
    assert Calendar.from_weekmask(UnreliableMask("1111100")) == Calendar()


def test_nominal_inputs_do_not_consult_an_unrelated_object_class() -> None:
    value = PrivateClass()
    calendar = Calendar()
    with pytest.raises(TypeError, match=r"must be a datetime\.date"):
        calendar.is_business_day(cast(date, value))
    with pytest.raises(ValueError, match="unknown roll"):
        Roll(value)
    with pytest.raises(TypeError, match="roll must be"):
        calendar.roll(date(2026, 1, 2), cast(str, value))
    assert calendar != value


def test_a_flag_iterable_is_rejected_as_soon_as_an_eighth_item_exists() -> None:
    def flags() -> Iterator[int]:
        yield from [1] * 8
        pytest.fail("the ninth item cannot make the mask valid")

    with pytest.raises(ValueError, match="seven"):
        Calendar.from_weekmask(cast("list[int]", flags()))


@pytest.mark.parametrize("protocol", range(pickle.HIGHEST_PROTOCOL + 1))
def test_public_constructor_round_trips_every_pickle_protocol(protocol: int) -> None:
    calendar = Calendar(weekend=(1, 6), holidays=(date(2026, 1, 2),))
    restored = pickle.loads(pickle.dumps(calendar, protocol))
    assert type(restored) is Calendar
    assert restored == calendar
    assert hash(restored) == hash(calendar)
    assert restored.holidays == (date(2026, 1, 2),)


def test_initialization_cannot_change_an_existing_calendar_hash() -> None:
    calendar = Calendar()
    found = {calendar}
    with pytest.raises(AttributeError, match="already initialized"):
        Calendar.__init__(calendar, weekend=(1,))
    assert calendar in found
    assert calendar == Calendar()


class ClosedOutput(io.StringIO):
    def flush(self) -> None:
        raise BrokenPipeError(errno.EPIPE, "closed output")


@pytest.mark.parametrize("args", [["--help"], ["--version"], ["is", "2026-01-02"]])
def test_closed_output_returns_one_for_all_success_paths(
    args: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("sys.stdout", ClosedOutput())
    assert main(args) == 1


def test_stdin_holiday_records_are_utf8_even_with_legacy_text_wrapper(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    buffer = io.BytesIO("\ufeff2026-01-05 # Año nuevo\r\n".encode("utf-8"))
    stream = io.TextIOWrapper(buffer, encoding="cp1252")
    monkeypatch.setattr("sys.stdin", stream)
    assert main(["add", "2026-01-02", "1", "--holidays", "-"]) == 0
    assert capsys.readouterr().out == "2026-01-06\n"
    assert not stream.closed


class RecordInput(io.StringIO):
    def read(self, size: int | None = -1) -> str:
        pytest.fail("holiday readers must not request the whole stream")


def test_holiday_input_is_processed_by_record(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("sys.stdin", RecordInput("# note\n2026-01-05\r\n"))
    assert main(["is", "2026-01-05", "--holidays", "-"]) == 1
    assert capsys.readouterr().out == "no\n"
