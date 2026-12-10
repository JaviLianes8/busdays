"""The ``Calendar``: a weekend and a holiday set, checked once and reused."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from datetime import date
from typing import SupportsIndex, cast

from busdays._kernel import Kernel, to_date
from busdays._months import iterate, month_day
from busdays._roll import Roll, adjust, parse_roll
from busdays._validate import (
    check_int,
    date_ordinal,
    holiday_ordinals,
    parse_weekmask,
    weekend_mask,
)

DEFAULT_WEEKEND = (5, 6)


class Calendar:
    """An immutable business-day calendar: which weekdays are off, and which dates.

    Holidays on weekend days are dropped and duplicates merged, as in numpy.
    Construction sorts holidays once. Counts take O(log holidays) time and offsets
    O(log(holidays) ** 2), however far apart the dates are.

    >>> Calendar().weekmask
    '1111100'
    """

    __slots__ = ("_kernel",)

    def __init__(
        self,
        weekend: Iterable[SupportsIndex] = DEFAULT_WEEKEND,
        holidays: Iterable[date] | None = None,
    ) -> None:
        if hasattr(self, "_kernel"):
            raise AttributeError("a calendar is already initialized")
        mask = weekend_mask(weekend)
        self._kernel = Kernel(mask, holiday_ordinals(holidays, mask))

    @classmethod
    def from_weekmask(
        cls, weekmask: str | Sequence[bool | int], holidays: Iterable[date] | None = None
    ) -> Calendar:
        """Build from a numpy style weekmask: ``"1111100"``, ``"Sun Mon Tue"`` or 7 flags.

        Day names are read without regard to case, and an all-zero mask is allowed
        (numpy refuses it); such a calendar has no business day.

        >>> Calendar.from_weekmask("Sun Mon Tue Wed Thu").weekend
        (4, 5)
        """
        mask = parse_weekmask(weekmask)
        return cls([day for day in range(7) if not mask[day]], holidays)

    @property
    def weekend(self) -> tuple[int, ...]:
        """The weekday numbers that are days off, Monday being 0.

        >>> Calendar().weekend
        (5, 6)
        """
        return tuple(day for day in range(7) if not self._kernel.mask[day])

    @property
    def weekmask(self) -> str:
        """The working weekdays as seven ``0``/``1`` characters, Monday first.

        >>> Calendar().weekmask
        '1111100'
        """
        return "".join("1" if working else "0" for working in self._kernel.mask)

    @property
    def holidays(self) -> tuple[date, ...]:
        """The holidays that fall on working weekdays, sorted and without duplicates.

        >>> from datetime import date
        >>> Calendar(holidays=[date(2026, 1, 1)]).holidays
        (datetime.date(2026, 1, 1),)
        """
        return tuple(date.fromordinal(ordinal) for ordinal in self._kernel.holidays)

    def __eq__(self, other: object) -> bool:
        if not issubclass(type(other), Calendar):
            return NotImplemented
        other = cast(Calendar, other)
        return (self._kernel.mask, self._kernel.holidays) == (
            other._kernel.mask,
            other._kernel.holidays,
        )

    def __reduce_ex__(self, protocol: SupportsIndex) -> str | tuple[object, ...]:
        if type(self) is not Calendar:
            return cast("str | tuple[object, ...]", super().__reduce_ex__(protocol))
        # Base instances use the public constructor, independent of the kernel layout.
        return (Calendar, (self.weekend, self.holidays))

    def __hash__(self) -> int:
        return hash((self._kernel.mask, self._kernel.holidays))

    def __repr__(self) -> str:
        return f"Calendar(weekend={self.weekend!r}, holidays={self.holidays!r})"

    def is_business_day(self, day: date) -> bool:
        """Return whether ``day`` is neither a weekend day nor a holiday.

        >>> Calendar().is_business_day(date(2026, 1, 3))
        False
        """
        return self._kernel.is_business(date_ordinal(day, "day"))

    def add_business_days(
        self, start: date, n: SupportsIndex, *, roll: Roll | str | None = None
    ) -> date:
        """Return the date ``n`` business days from ``start``.

        Without ``roll``, only the days landed on are counted: ``start`` need not be a
        business day, ``0`` returns it unchanged and any other ``n`` lands on a business
        day. With ``roll``, ``start`` is first adjusted by that convention and ``n`` is
        then counted from it, as ``numpy.busday_offset`` does.

        >>> Calendar().add_business_days(date(2026, 1, 2), 1)
        datetime.date(2026, 1, 5)
        """
        ordinal = date_ordinal(start, "start")
        steps = check_int(n, "n")
        kernel = self._kernel
        if roll is not None:
            rolled = adjust(kernel, ordinal, parse_roll(roll))
            if steps == 0:
                return to_date(rolled)
            if not kernel.is_business(rolled):
                raise ValueError(
                    "the unadjusted start is not a business day, so there is nothing to count from"
                )
            return to_date(kernel.nth(kernel.before(rolled) + 1 + steps))
        if steps == 0:
            return start if type(start) is date else to_date(ordinal)
        if steps > 0:
            return to_date(kernel.nth(kernel.before(ordinal + 1) + steps))
        return to_date(kernel.nth(kernel.before(ordinal) + steps + 1))

    def business_days_between(self, a: date, b: date) -> int:
        """Count business days in the half-open interval ``[a, b)``.

        The count is antisymmetric: swapping the dates negates it.

        >>> Calendar().business_days_between(date(2026, 1, 5), date(2026, 1, 12))
        5
        """
        start = date_ordinal(a, "a")
        return self._kernel.count(start, date_ordinal(b, "b"))

    def next_business_day(self, day: date) -> date:
        """Return the first business day strictly after ``day``.

        >>> Calendar().next_business_day(date(2026, 1, 2))
        datetime.date(2026, 1, 5)
        """
        return self.add_business_days(day, 1)

    def prev_business_day(self, day: date) -> date:
        """Return the last business day strictly before ``day``.

        >>> Calendar().prev_business_day(date(2026, 1, 5))
        datetime.date(2026, 1, 2)
        """
        return self.add_business_days(day, -1)

    def roll(self, day: date, convention: Roll | str = Roll.FOLLOWING) -> date:
        """Adjust ``day`` according to ``convention``.

        ``UNADJUSTED`` keeps the same date even when it is not a business day.

        >>> Calendar().roll(date(2026, 1, 31), "modifiedfollowing")
        datetime.date(2026, 1, 30)
        """
        ordinal = date_ordinal(day, "day")
        return to_date(adjust(self._kernel, ordinal, parse_roll(convention)))

    def business_days(self, start: date, stop: date) -> Iterator[date]:
        """Yield the business days in ``[start, stop)`` in order; nothing if ``stop <= start``.

        >>> list(Calendar().business_days(date(2026, 1, 2), date(2026, 1, 5)))
        [datetime.date(2026, 1, 2)]
        """
        first = date_ordinal(start, "start")
        last = date_ordinal(stop, "stop")
        return iterate(self._kernel, first, last)

    def first_business_day(self, year: SupportsIndex, month: SupportsIndex) -> date:
        """Return the first business day of the month; ``ValueError`` if it has none.

        >>> Calendar().first_business_day(2026, 2)
        datetime.date(2026, 2, 2)
        """
        return month_day(self._kernel, year, month, last=False)

    def last_business_day(self, year: SupportsIndex, month: SupportsIndex) -> date:
        """Return the last business day of the month; ``ValueError`` if it has none.

        >>> Calendar().last_business_day(2026, 1)
        datetime.date(2026, 1, 30)
        """
        return month_day(self._kernel, year, month, last=True)
