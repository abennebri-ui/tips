"""Expected count for a team in one match.

base = league average x venue factor x the team's shrunk "for" ratio
       x the opponent's shrunk "against" ratio
mean = league average x exp(c) x (base / league average)^w
       x exp(b_sup x supremacy + b_total x (chance of over 2.5 goals - 0.5))

The second line is the match-odds term. Its coefficients are fitted per stat
by the measurement scripts; without odds the base is returned and flagged.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from fairprice.devig import MatchOdds
from fairprice.rates import recency_weights, shrink_ratio

RATIO_FLOOR = 0.2
RATIO_CEILING = 5.0


@dataclass(frozen=True)
class TeamMatch:
    """One past match: what the team made, what it conceded, and where."""

    made: float
    conceded: float
    at_home: bool


@dataclass(frozen=True)
class TeamSummary:
    """Averages over a team's last few matches, when match-by-match rows are not on hand.

    StatsHub returns totals for the last N league games in one call but not the
    rows. A flat average over the last 20 forecasts almost as well as the
    recency-weighted rows once match odds are used (measurement/window_check.py).
    """

    made_per_match: float
    conceded_per_match: float
    matches: int
    home_matches: int

    def __post_init__(self) -> None:
        if self.matches < 0 or not 0 <= self.home_matches <= self.matches:
            raise ValueError("home_matches must be between 0 and matches")
        for value in (self.made_per_match, self.conceded_per_match):
            if not math.isfinite(value) or value < 0:
                raise ValueError("per-match averages must be finite and not negative")


History = Sequence[TeamMatch] | TeamSummary


@dataclass(frozen=True)
class TeamStatConstants:
    venue_home: float
    venue_away: float
    shrink_k_for: float
    shrink_k_against: float
    half_life: float
    dispersion: float
    odds_c: float
    odds_w: float
    odds_sup: float
    odds_total: float
    security: str = "secure"

    def venue(self, at_home: bool) -> float:
        return self.venue_home if at_home else self.venue_away


@dataclass(frozen=True)
class TeamMean:
    """A team's expected count and the pieces it was built from."""

    mean: float
    base: float
    league_avg: float
    venue: float
    ratio_for: float
    ratio_against: float
    used_odds: bool

    @property
    def usual(self) -> float:
        """The team's typical count against an average opponent at a neutral venue."""
        return self.league_avg * self.ratio_for

    @property
    def match_factor(self) -> float:
        """How far this match lifts or lowers the team against its usual level."""
        return self.mean / self.usual

    @property
    def opponent_view_factor(self) -> float:
        """This team's count relative to what an average side makes against its opponent.

        Used for stats a player draws from the other team, such as fouls won.
        """
        return self.mean / (self.league_avg * self.ratio_against)


def _summary_ratio(
    summary: TeamSummary, league_avg: float, constants: TeamStatConstants, side: str
) -> tuple[float, float]:
    if summary.matches == 0:
        return 1.0, 0.0
    home_share = summary.home_matches / summary.matches
    if side == "made":
        count, share = summary.made_per_match, home_share
    else:
        count, share = summary.conceded_per_match, 1.0 - home_share
    venue = share * constants.venue_home + (1.0 - share) * constants.venue_away
    return count / (venue * league_avg), float(summary.matches)


def raw_ratio(
    history: History,
    league_avg: float,
    constants: TeamStatConstants,
    *,
    side: str,
) -> tuple[float, float]:
    """Recency-weighted ratio of a team's counts to the league's, and its weighted sample.

    side "made": what the team produces, each match divided by the venue factor
    it played under. side "conceded": what it allows, divided by the venue
    factor its opponent played under. A TeamSummary counts every match equally.
    """
    if side not in ("made", "conceded"):
        raise ValueError(f"side must be 'made' or 'conceded', got {side!r}")
    if not math.isfinite(league_avg) or league_avg <= 0:
        raise ValueError(f"league average must be positive, got {league_avg!r}")
    if isinstance(history, TeamSummary):
        return _summary_ratio(history, league_avg, constants, side)
    if not history:
        return 1.0, 0.0
    weights = recency_weights(len(history), constants.half_life)
    if side == "made":
        counts = np.array([m.made for m in history], dtype=float)
        venues = np.array([constants.venue(m.at_home) for m in history], dtype=float)
    else:
        counts = np.array([m.conceded for m in history], dtype=float)
        venues = np.array([constants.venue(not m.at_home) for m in history], dtype=float)
    if np.any(counts < 0) or not np.all(np.isfinite(counts)):
        raise ValueError("match counts must be finite and not negative")
    ratio = float((weights * counts).sum() / (weights * venues * league_avg).sum())
    return ratio, float(weights.sum())


def strength_ratio(
    history: History,
    league_avg: float,
    constants: TeamStatConstants,
    *,
    side: str,
) -> float:
    """The raw ratio shrunk toward 1 by the stat's shrink constant."""
    ratio, sample = raw_ratio(history, league_avg, constants, side=side)
    shrink_k = constants.shrink_k_for if side == "made" else constants.shrink_k_against
    return shrink_ratio(ratio, sample, shrink_k)


def odds_multiplier(odds: MatchOdds, constants: TeamStatConstants) -> float:
    """The part of the match-odds term that depends on the prices themselves."""
    return math.exp(
        constants.odds_sup * odds.supremacy + constants.odds_total * (odds.p_over25 - 0.5)
    )


def team_mean(
    league_avg: float,
    at_home: bool,
    team_history: History,
    opponent_history: History,
    constants: TeamStatConstants,
    odds: MatchOdds | None = None,
) -> TeamMean:
    """Expected count for the team in this match, with the pieces it was built from."""
    ratio_for = strength_ratio(team_history, league_avg, constants, side="made")
    ratio_against = strength_ratio(opponent_history, league_avg, constants, side="conceded")
    venue = constants.venue(at_home)
    base = league_avg * venue * ratio_for * ratio_against
    if odds is None:
        return TeamMean(base, base, league_avg, venue, ratio_for, ratio_against, False)
    relative = min(RATIO_CEILING, max(RATIO_FLOOR, base / league_avg))
    mean = (
        league_avg
        * math.exp(constants.odds_c)
        * relative**constants.odds_w
        * odds_multiplier(odds, constants)
    )
    return TeamMean(mean, base, league_avg, venue, ratio_for, ratio_against, True)
