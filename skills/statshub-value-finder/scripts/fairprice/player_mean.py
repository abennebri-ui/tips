"""A player's expected count per 90 minutes, before minutes are applied.

own rate   = recency-weighted count per 90 over his starts
prior      = last season's rate shrunk to his position's average
per 90     = own rate shrunk to the prior (exposure counted in 90s)
this match = per 90 x match factor (venue, opponent, match odds)
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np

from fairprice.rates import recency_weights, shrink_rate

FULL_MATCH = 90.0
FACTOR_FLOOR = 0.4
FACTOR_CEILING = 2.5


@dataclass(frozen=True)
class PlayerMatch:
    """One past appearance: minutes played, the count, and whether he started."""

    minutes: float
    count: float
    started: bool


@dataclass(frozen=True)
class PlayerStatConstants:
    shrink_k: float
    half_life: float
    dispersion: float
    position_per90: Mapping[str, float]
    replacement_per90: Mapping[str, float]
    sub_multiplier: Mapping[str, float]
    prior_shrink_k: float
    penalty_taker_add: float = 0.0
    security: str = "secure"


@dataclass(frozen=True)
class PlayerRate:
    per90: float
    own_per90: float
    prior_per90: float
    exposure_90s: float


def position_rate(position: str, table: Mapping[str, float]) -> float:
    if position not in table:
        raise ValueError(f"unknown position {position!r}; expected one of {sorted(table)}")
    return table[position]


def prior_per90(
    position: str,
    constants: PlayerStatConstants,
    last_season_minutes: float = 0.0,
    last_season_count: float = 0.0,
) -> float:
    """Last season's rate shrunk to the position average; the average alone if none."""
    base = position_rate(position, constants.position_per90)
    if last_season_minutes < 0 or last_season_count < 0:
        raise ValueError("last-season minutes and count must not be negative")
    if last_season_minutes == 0:
        return base
    exposure = last_season_minutes / FULL_MATCH
    return shrink_rate(last_season_count / exposure, exposure, base, constants.prior_shrink_k)


def own_rate(history: Sequence[PlayerMatch], half_life: float) -> tuple[float, float]:
    """Recency-weighted count per 90 over starts, and the weighted number of 90s behind it."""
    starts = [m for m in history if m.started and m.minutes > 0]
    for match in starts:
        if match.count < 0 or not math.isfinite(match.count) or not math.isfinite(match.minutes):
            raise ValueError("match minutes and counts must be finite and not negative")
    if not starts:
        return 0.0, 0.0
    weights = recency_weights(len(starts), half_life)
    minutes = float((weights * np.array([m.minutes for m in starts])).sum())
    count = float((weights * np.array([m.count for m in starts])).sum())
    exposure = minutes / FULL_MATCH
    return count / exposure, exposure


def player_rate(
    position: str,
    history: Sequence[PlayerMatch],
    constants: PlayerStatConstants,
    last_season_minutes: float = 0.0,
    last_season_count: float = 0.0,
    is_penalty_taker: bool = False,
) -> PlayerRate:
    """His shrunk rate per 90 with the pieces it was built from."""
    prior = prior_per90(position, constants, last_season_minutes, last_season_count)
    own, exposure = own_rate(history, constants.half_life)
    per90 = shrink_rate(own, exposure, prior, constants.shrink_k)
    if is_penalty_taker:
        per90 += constants.penalty_taker_add
    return PlayerRate(per90, own, prior, exposure)


def match_factor(
    venue_factor: float = 1.0,
    opponent_ratio: float = 1.0,
    odds_multiplier: float = 1.0,
    opponent_elasticity: float = 1.0,
) -> float:
    """Multiplier on a player's rate for this match, kept inside sane bounds."""
    for name, value in (
        ("venue_factor", venue_factor),
        ("opponent_ratio", opponent_ratio),
        ("odds_multiplier", odds_multiplier),
    ):
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be positive, got {value!r}")
    raw = float(venue_factor * math.pow(opponent_ratio, opponent_elasticity) * odds_multiplier)
    return min(FACTOR_CEILING, max(FACTOR_FLOOR, raw))
