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

from fairprice.constants import load
from fairprice.price import price_match


def run(text: str) -> tuple[dict[str, Any], int]:
    """Price the request in ``text``; returns the reply and the exit status."""
    try:
        request = json.loads(text)
        if not isinstance(request, dict):
            raise ValueError("the request must be a JSON object")
        return {"ok": True, "data": price_match(request, load()), "error": None}, 0
    except json.JSONDecodeError as error:
        return {"ok": False, "data": None, "error": f"input is not valid JSON: {error}"}, 1
    except (ValueError, KeyError, TypeError, FileNotFoundError) as error:
        return {"ok": False, "data": None, "error": f"{type(error).__name__}: {error}"}, 1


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
