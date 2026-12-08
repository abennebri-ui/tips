"""Strict readers for values in a request.

A request arrives as decoded JSON, so a value may be text where a number is
meant, a number where a flag is meant, or NaN / Infinity. Each reader accepts
only the real thing and says which field was wrong.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any


def need(block: Mapping[str, Any], key: str, where: str) -> Any:
    if key not in block or block[key] is None:
        raise ValueError(f"missing '{key}' in {where}")
    return block[key]


def number(value: Any, where: str, minimum: float = 0.0, maximum: float = math.inf) -> float:
    """A real, finite number within the bounds (a flag or text is refused)."""
    wanted = (
        f"at least {minimum:g}" if maximum == math.inf else f"between {minimum:g} and {maximum:g}"
    )
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{where} must be a number {wanted}, got {value!r}")
    if not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError(f"{where} must be a number {wanted}, got {value!r}")
    return float(value)


def whole(value: Any, where: str) -> int:
    """A count of zero or more; 20.0 is accepted, 2.9 is not."""
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
        or value != int(value)
    ):
        raise ValueError(f"{where} must be a whole number of zero or more, got {value!r}")
    return int(value)


def flag(value: Any, where: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{where} must be true or false, got {value!r}")
    return value


def mapping(value: Any, where: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{where} must be an object, got {value!r}")
    return value


def rows(value: Any, where: str) -> Sequence[Any]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise ValueError(f"{where} must be a list, got {value!r}")
    return value


def half_line(value: Any, where: str) -> float:
    """A betting line such as 1.5; "2 or more" must be given as 1.5."""
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
        or value % 1 != 0.5
    ):
        raise ValueError(f"{where} must end in .5 (2 or more is 1.5), got {value!r}")
    return float(value)
