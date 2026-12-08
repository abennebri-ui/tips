"""Command line entry: read one match as JSON on standard input, write fair prices.

    python -m fairprice.cli < match.json
    python -m fairprice.cli --pretty < match.json     (indented, for reading by eye)

The reply is always one JSON object: {"ok": true, "data": ..., "error": null}
or {"ok": false, "data": null, "error": "what was wrong"} with exit status 1.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from typing import Any, TextIO

from fairprice import constants as constants_module
from fairprice.constants import load
from fairprice.price import price_match

# Anything a malformed request or constants file can raise. ArithmeticError
# covers overflow and division by zero; OSError covers an unreadable file.
EXPECTED_ERRORS = (
    ValueError,
    KeyError,
    TypeError,
    AttributeError,
    IndexError,
    ArithmeticError,
    MemoryError,
    OSError,
)

__all__ = ["constants_module", "load", "main", "run"]


def _failure(message: str) -> tuple[dict[str, Any], int]:
    return {"ok": False, "data": None, "error": message}, 1


def run(text: str) -> tuple[dict[str, Any], int]:
    """Price the request in ``text``; returns the reply and the exit status."""
    try:
        request = json.loads(text)
    except json.JSONDecodeError as error:
        return _failure(f"input is not valid JSON: {error}")
    if not isinstance(request, dict):
        return _failure("ValueError: the request must be a JSON object")
    try:
        return {"ok": True, "data": price_match(request, load()), "error": None}, 0
    except EXPECTED_ERRORS as error:
        return _failure(f"{type(error).__name__}: {error}")


def main(
    argv: Sequence[str] | None = None, stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout
) -> int:
    parser = argparse.ArgumentParser(description="Fair prices for one match, JSON in and out.")
    parser.add_argument("--pretty", action="store_true", help="indent the reply")
    args = parser.parse_args(argv)
    reply, status = run(stdin.read())
    json.dump(reply, stdout, indent=1 if args.pretty else None)
    stdout.write("\n")
    return status


if __name__ == "__main__":
    sys.exit(main())
