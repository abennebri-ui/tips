"""Minutes as a distribution, not an average.

A starter either finishes the match or leaves at some minute. The chance he
finishes comes from his position, adjusted by his own record of finishing,
shrunk toward the position figure. A bench player may or may not come on.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

FULL_MATCH = 90.0


@dataclass(frozen=True)
class MinutesDist:
    """Possible minutes played and the chance of each."""

    minutes: tuple[float, ...]
    probs: tuple[float, ...]

    def __post_init__(self) -> None:
        if len(self.minutes) != len(self.probs) or not self.minutes:
            raise ValueError("minutes and probabilities must be the same non-zero length")
        if any(p < 0 for p in self.probs) or abs(sum(self.probs) - 1.0) > 1e-6:
            raise ValueError("minutes probabilities must be non-negative and sum to 1")
        if any(m < 0 or m > FULL_MATCH for m in self.minutes):
            raise ValueError("minutes must lie between 0 and 90")

    @property
    def mean(self) -> float:
        return sum(m * p for m, p in zip(self.minutes, self.probs, strict=True))

    @property
    def p_full(self) -> float:
        return sum(p for m, p in zip(self.minutes, self.probs, strict=True) if m >= FULL_MATCH)


@dataclass(frozen=True)
class PositionMinutes:
    """For starters at one position: chance of finishing, and exit minutes if not."""

    p_full: float
    exit_minutes: tuple[float, ...]
    exit_probs: tuple[float, ...]


@dataclass(frozen=True)
class BenchMinutes:
    """For bench players at one position: chance of coming on, and minutes if so."""

    p_appear: float
    minutes: tuple[float, ...]
    probs: tuple[float, ...]


@dataclass(frozen=True)
class MinutesConstants:
    starter: Mapping[str, PositionMinutes]
    bench: Mapping[str, BenchMinutes]
    finish_shrink_k: float


def certain(minutes: float) -> MinutesDist:
    """A known number of minutes (used for checks and for average-minutes pricing)."""
    return MinutesDist((minutes,), (1.0,))


def starter_minutes(
    position: str,
    constants: MinutesConstants,
    own_starts: int = 0,
    own_full_matches: int = 0,
) -> MinutesDist:
    """Minutes distribution for a player known to start."""
    if position not in constants.starter:
        raise ValueError(f"unknown position {position!r}; expected {sorted(constants.starter)}")
    if own_starts < 0 or own_full_matches < 0 or own_full_matches > own_starts:
        raise ValueError("own_full_matches must be between 0 and own_starts")
    table = constants.starter[position]
    k = constants.finish_shrink_k
    p_full = (own_full_matches + k * table.p_full) / (own_starts + k) if own_starts + k else 1.0
    exits = tuple((1.0 - p_full) * p for p in table.exit_probs)
    return MinutesDist(table.exit_minutes + (FULL_MATCH,), exits + (p_full,))


def bench_minutes(position: str, constants: MinutesConstants) -> tuple[float, MinutesDist]:
    """Chance a bench player comes on, and his minutes distribution if he does."""
    if position not in constants.bench:
        raise ValueError(f"unknown position {position!r}; expected {sorted(constants.bench)}")
    table = constants.bench[position]
    return table.p_appear, MinutesDist(table.minutes, table.probs)
