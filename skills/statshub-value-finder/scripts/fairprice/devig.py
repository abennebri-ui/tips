"""Remove the bookmaker's margin from quoted prices.

Two-way and three-way markets use the multiplicative method (each implied
chance divided by their sum). One-sided ladders have no other side to read the
margin from, so the margin is a stated assumption passed in by the caller.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

MIN_DECIMAL_ODDS = 1.0


def _implied(odds: float) -> float:
    if not math.isfinite(odds) or odds <= MIN_DECIMAL_ODDS:
        raise ValueError(f"decimal odds must be above 1, got {odds!r}")
    return 1.0 / odds


def multiplicative(odds: Sequence[float]) -> tuple[float, ...]:
    """Fair chances for a complete set of outcomes; they sum to one."""
    if len(odds) < 2:
        raise ValueError("need the prices of every outcome, at least two")
    implied = [_implied(price) for price in odds]
    total = sum(implied)
    return tuple(chance / total for chance in implied)


def overround(odds: Sequence[float]) -> float:
    """The book's margin on a complete set of outcomes (0.05 means 5%)."""
    return sum(_implied(price) for price in odds) - 1.0


def one_sided(odds: float, margin: float) -> float:
    """Fair chance behind a single quoted price, given an assumed margin."""
    if not math.isfinite(margin) or margin < 0:
        raise ValueError(f"margin must be zero or more, got {margin!r}")
    return _implied(odds) / (1.0 + margin)


@dataclass(frozen=True)
class MatchOdds:
    """Fair match chances from one team's point of view."""

    p_win: float
    p_draw: float
    p_lose: float
    p_over25: float

    @property
    def supremacy(self) -> float:
        return self.p_win - self.p_lose


def match_odds(
    home: float, draw: float, away: float, over25: float, under25: float, *, for_home: bool
) -> MatchOdds:
    """Fair match chances for the home or the away side from quoted prices."""
    p_home, p_draw, p_away = multiplicative([home, draw, away])
    p_over, _ = multiplicative([over25, under25])
    if for_home:
        return MatchOdds(p_home, p_draw, p_away, p_over)
    return MatchOdds(p_away, p_draw, p_home, p_over)
