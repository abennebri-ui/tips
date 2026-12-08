"""Chance a player is shown a card.

Built from his fouls distribution: the chance of a card rises with fouls
committed, by position. The level is then scaled by how many cards this league
and this referee show. A player's own card history carries almost no weight in
the measurements, so it is not an input.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from fairprice.counts import Pmf
from fairprice.rates import shrink_ratio

MAX_CARD_CHANCE = 0.95


def referee_factor(
    referee_cards_per_game: float,
    referee_games: float,
    league_cards_per_game: float,
    shrink_k: float,
) -> float:
    """The referee's card level relative to the league, shrunk toward 1."""
    if league_cards_per_game <= 0 or referee_cards_per_game < 0:
        raise ValueError("card levels must be positive (league) and not negative (referee)")
    return shrink_ratio(referee_cards_per_game / league_cards_per_game, referee_games, shrink_k)


def card_chance(
    fouls: Pmf,
    given_fouls: Sequence[float],
    level_factor: float = 1.0,
) -> float:
    """Chance of a card: sum over fouls of P(fouls) x P(card | fouls), times the level.

    given_fouls[i] is the chance of a card given i fouls; the last entry covers
    that many fouls or more.
    """
    if not given_fouls or any(not 0.0 <= q <= 1.0 for q in given_fouls):
        raise ValueError("card-given-fouls chances must be between 0 and 1")
    if not math.isfinite(level_factor) or level_factor <= 0:
        raise ValueError(f"level factor must be positive, got {level_factor!r}")
    last = len(given_fouls) - 1
    raw = sum(float(p) * given_fouls[min(i, last)] for i, p in enumerate(fouls))
    return min(MAX_CARD_CHANCE, raw * level_factor)


def either_carded(p_starter: float, p_replacement: float) -> float:
    """Chance the starter or his replacement is carded (carry-over card markets)."""
    for value in (p_starter, p_replacement):
        if not 0.0 <= value <= 1.0:
            raise ValueError("card chances must be between 0 and 1")
    return 1.0 - (1.0 - p_starter) * (1.0 - p_replacement)
