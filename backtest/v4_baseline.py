"""The rules v4 arithmetic, kept in one place as the "old" side of old against new.

Implements v4 SKILL.md steps 3 (season model), 5, 6 and 8 as written: venue
1.08 and 0.92, team shrink n/(n+10), player shrink constants 10 or 25 counted
in games, average minutes, one distribution with dispersion 1.2. Left out:
the venue-split model of step 3 and the position-vs-opponent factor of step 7,
both of which need data the comparison inputs do not hold.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from scipy.stats import nbinom, poisson

VENUE_HOME = 1.08
VENUE_AWAY = 0.92
TEAM_SHRINK_K = 10.0
PLAYER_SHRINK_K = {"shots": 10.0, "sot": 25.0, "tackles": 25.0, "fouls": 25.0, "fouls_won": 25.0}
DISPERSION = 1.2
POISSON_BELOW = 1.02
FULL_MATCH = 90.0


def p_over(mean: float, line: float, disp: float = DISPERSION) -> float:
    """v4 step 8, unchanged: chance of going over the line."""
    if mean < 0 or line < 0:
        raise ValueError("mean and line must not be negative")
    k = math.floor(line)
    if mean == 0:
        return 0.0
    if disp <= POISSON_BELOW:
        return float(1 - poisson.cdf(k, mean))
    var = mean * disp
    r = mean**2 / (var - mean)
    return float(1 - nbinom.cdf(k, r, r / (r + mean)))


def _shrink(ratio: float, sample: float, shrink_k: float) -> float:
    return 1.0 + (sample / (sample + shrink_k)) * (ratio - 1.0)


def team_mean(
    league_avg: float, at_home: bool, team_for: float, opponent_against: float, matches: float
) -> float:
    """v4 step 3 season model: league average x venue x two shrunk ratios."""
    if league_avg <= 0 or matches < 0:
        raise ValueError("league average must be positive and matches not negative")
    venue = VENUE_HOME if at_home else VENUE_AWAY
    return (
        league_avg
        * venue
        * _shrink(team_for / league_avg, matches, TEAM_SHRINK_K)
        * _shrink(opponent_against / league_avg, matches, TEAM_SHRINK_K)
    )


def player_rate(stat: str, history: Sequence[tuple[float, float]], prior_per90: float) -> float:
    """v4 step 5: his rate per 90 over his starts, shrunk by games toward the prior."""
    if stat not in PLAYER_SHRINK_K:
        raise ValueError(f"unknown stat {stat!r}; expected {sorted(PLAYER_SHRINK_K)}")
    games = len(history)
    minutes = sum(m for m, _ in history)
    own = sum(c for _, c in history) / (minutes / FULL_MATCH) if minutes > 0 else 0.0
    shrink_k = PLAYER_SHRINK_K[stat]
    return (games * own + shrink_k * prior_per90) / (games + shrink_k)


def expected_minutes(history: Sequence[tuple[float, float]]) -> float:
    """v4 step 6: average minutes over his recent starts."""
    if not history:
        raise ValueError("no starts to average minutes over")
    return sum(m for m, _ in history) / len(history)


def player_mean(rate_per90: float, minutes: float, team_factor: float = 1.0) -> float:
    """v4 step 8: rate x minutes x how far the team's mean sits from its usual."""
    if rate_per90 < 0 or minutes < 0 or team_factor <= 0:
        raise ValueError("rate and minutes must not be negative; team factor must be positive")
    return rate_per90 * minutes / FULL_MATCH * team_factor
