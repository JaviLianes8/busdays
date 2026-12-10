"""Command line diagnostics that do not echo arbitrary arguments."""

from __future__ import annotations

import argparse
import sys
from typing import TYPE_CHECKING, NoReturn

if TYPE_CHECKING:
    from _typeshed import SupportsWrite


class Parser(argparse.ArgumentParser):
    def _print_message(self, message: str, file: SupportsWrite[str] | None = None) -> None:
        if message and file is sys.stdout:
            # argparse may silently drop a write error, leaving help with status zero.
            file.write(message)
        else:
            super()._print_message(message, file)

    def error(self, message: str) -> NoReturn:
        if "invalid choice:" in message:
            message = "invalid command; use --help for the command list"
        elif message.startswith("unrecognized arguments:"):
            message = "unrecognized arguments; use --help for usage"
        elif message.startswith("ambiguous option:") or "ignored explicit argument" in message:
            message = "invalid option; use --help for usage"
        elif len(message) > 300:
            message = "invalid arguments; use --help for usage"
        super().error(message)
