"""Read CLI holiday records without retaining the whole input stream."""

from __future__ import annotations

import argparse
import io
import re
import sys
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import TextIO

STDIN = Path("-")
BOM = "\ufeff"


def parse_date(text: str) -> date:
    try:
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
            return date.fromisoformat(text)
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("not an ISO date (YYYY-MM-DD)")


@contextmanager
def _text_records(path: Path) -> Iterator[TextIO]:
    if path != STDIN:
        with path.open(encoding="utf-8") as file:
            yield file
        return
    binary = getattr(sys.stdin, "buffer", None)
    if binary is None:
        yield sys.stdin
        return
    stream = io.TextIOWrapper(binary, encoding="utf-8")
    try:
        yield stream
    finally:
        # The command does not own standard input.
        stream.detach()


def _dates(stream: TextIO) -> Iterator[date]:
    number = 0
    for chunk in stream:
        if number == 0:
            chunk = chunk.lstrip(BOM)
        for line in chunk.splitlines():
            number += 1
            entry = line.partition("#")[0].strip()
            if entry:
                try:
                    yield parse_date(entry)
                except argparse.ArgumentTypeError as error:
                    raise ValueError(f"holiday file line {number}: {error}") from None


def read_holidays(paths: Sequence[Path]) -> list[date]:
    if paths.count(STDIN) > 1:
        raise ValueError("standard input can be given as --holidays only once")
    found: list[date] = []
    for path in paths:
        try:
            with _text_records(path) as stream:
                found.extend(_dates(stream))
        except (OSError, UnicodeError):
            raise ValueError("cannot read a holiday file as UTF-8") from None
    return found
