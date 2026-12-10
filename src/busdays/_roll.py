"""Business day conventions: how a date that is not a business day is moved."""

from __future__ import annotations

from datetime import date
from enum import Enum, EnumMeta
from typing import cast

from busdays._kernel import MAX_ORDINAL, MIN_ORDINAL, Kernel

# numpy spells two of the modes differently; both spellings are accepted.
_ALIASES = {"forward": "following", "backward": "preceding"}


class _RollMeta(EnumMeta):
    def __call__(cls, value: object) -> Roll:  # type: ignore[override]
        # Enum formats the original value even when _missing_ raises an error.
        return cast("type[Roll]", cls)._missing_(value)


class Roll(str, Enum, metaclass=_RollMeta):
    """A business day convention, named as in numpy where numpy has it.

    ``Roll("modified_following")``, ``Roll("ModifiedFollowing")`` and numpy's
    ``"forward"`` and ``"backward"`` are all accepted.

    >>> str(Roll("modified_following"))
    'modifiedfollowing'

    Unknown values raise ``ValueError`` without quoting the input.
    """

    FOLLOWING = "following"
    PRECEDING = "preceding"
    MODIFIED_FOLLOWING = "modifiedfollowing"
    MODIFIED_PRECEDING = "modifiedpreceding"
    HALF_MONTH_MODIFIED_FOLLOWING = "halfmonthmodifiedfollowing"
    NEAREST = "nearest"
    UNADJUSTED = "unadjusted"
    RAISE = "raise"

    def __str__(self) -> str:
        return self.value

    @classmethod
    def _missing_(cls, value: object) -> Roll:
        if not issubclass(type(value), str):
            raise ValueError("unknown roll: expected a convention name")
        key = "".join(char for char in str.lower(cast(str, value)) if char not in "_- ")
        key = _ALIASES.get(key, key)
        for member in cls:
            if member.value == key:
                return member
        raise ValueError("unknown roll: expected a convention name")


def parse_roll(value: Roll | str) -> Roll:
    if not issubclass(type(value), str):
        raise TypeError("roll must be a Roll or a string")
    try:
        return Roll(value)
    except ValueError:
        names = ", ".join(member.value for member in Roll)
        raise ValueError(f"unknown roll; expected one of {names}") from None


def _month(ordinal: int) -> tuple[int, int] | None:
    if not MIN_ORDINAL <= ordinal <= MAX_ORDINAL:
        return None
    day = date.fromordinal(ordinal)
    return (day.year, day.month)


def _day(ordinal: int) -> int:
    return date.fromordinal(ordinal).day


def adjust(kernel: Kernel, ordinal: int, roll: Roll) -> int:
    """Apply ``roll`` to ``ordinal``; a business day is returned unchanged."""
    if roll is Roll.UNADJUSTED or kernel.is_business(ordinal):
        return ordinal
    if roll is Roll.RAISE:
        raise ValueError("the date is not a business day")
    if roll in (Roll.PRECEDING, Roll.MODIFIED_PRECEDING):
        earlier = kernel.preceding(ordinal)
        if roll is Roll.PRECEDING or _month(earlier) == _month(ordinal):
            return earlier
        return kernel.following(ordinal)
    later = kernel.following(ordinal)
    if roll is Roll.FOLLOWING:
        return later
    if roll is Roll.NEAREST:
        earlier = kernel.preceding(ordinal)
        # Ties go forward. A side that leaves the supported dates never wins.
        if later > MAX_ORDINAL or (earlier >= MIN_ORDINAL and ordinal - earlier < later - ordinal):
            return earlier
        return later
    same_month = _month(later) == _month(ordinal)
    if roll is Roll.HALF_MONTH_MODIFIED_FOLLOWING and same_month:
        same_month = not (_day(ordinal) <= 15 < _day(later))
    return later if same_month else kernel.preceding(ordinal)


def offset(kernel: Kernel, ordinal: int, steps: int, roll: Roll | str | None) -> int:
    """Count from an ordinal; an explicit convention first adjusts the start."""
    if roll is not None:
        rolled = adjust(kernel, ordinal, parse_roll(roll))
        if steps == 0:
            return rolled
        if not kernel.is_business(rolled):
            raise ValueError(
                "the unadjusted start is not a business day, so there is nothing to count from"
            )
        return kernel.nth(kernel.before(rolled) + 1 + steps)
    if steps > 0:
        return kernel.nth(kernel.before(ordinal + 1) + steps)
    return kernel.nth(kernel.before(ordinal) + steps + 1)
