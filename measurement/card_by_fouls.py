"""Chance a starter is carded, given the fouls he commits, by position.

"Carded" means at least one yellow or red card in the match, which is how a
"player to be carded" bet settles. Also reports the level of cards per match in
the sample, the reference against which a league's or referee's level is scaled.

Run:  python -m measurement.card_by_fouls [--max-season 2026]
"""

from __future__ import annotations

import argparse
import logging
from dataclasses import dataclass

import pandas as pd

from measurement.data import OUTFIELD, load_player_matches

LOG = logging.getLogger("measurement.card_by_fouls")

FIVE_SUB_ERA_FROM = 2023
MAX_FOULS_BUCKET = 3
MIN_BUCKET_STARTS = 200  # thinner buckets reuse the bucket below
POSITIONS = OUTFIELD + ("GK",)


@dataclass(frozen=True)
class CardFit:
    given_fouls: dict[str, list[float]]
    carded_per_start: dict[str, float]
    reference_cards_per_game: float
    starts: int
    seasons: str


def measure(max_season: int) -> CardFit:
    table = load_player_matches("misc")
    era = table[(table["season"] >= FIVE_SUB_ERA_FROM) & (table["season"] <= max_season)]
    starts = era[era["start"] & era["pg"].isin(POSITIONS)].copy()
    starts["carded"] = (starts["CrdY"].fillna(0) + starts["CrdR"].fillna(0)) > 0
    starts["bucket"] = starts["Fls"].fillna(0).clip(upper=MAX_FOULS_BUCKET).astype(int)
    grouped = starts.groupby(["pg", "bucket"])["carded"]
    rates = grouped.mean().where(grouped.size() >= MIN_BUCKET_STARTS).unstack("bucket")
    rates = rates.ffill(axis=1)
    cards = era["CrdY"].fillna(0).sum() + era["CrdR"].fillna(0).sum()
    return CardFit(
        given_fouls={
            str(position): [round(float(v), 4) for v in rates.loc[position]]
            for position in rates.index
        },
        carded_per_start={
            str(position): round(float(v), 4)
            for position, v in starts.groupby("pg")["carded"].mean().items()
        },
        reference_cards_per_game=round(float(cards / era["mid"].nunique()), 3),
        starts=int(len(starts)),
        seasons=f"season end years {FIVE_SUB_ERA_FROM} to {int(era['season'].max())}",
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--max-season", type=int, default=2026, help="last season end year used")
    fit = measure(parser.parse_args().max_season)
    LOG.info("cards per game %s | starts %s", fit.reference_cards_per_game, fit.starts)
    LOG.info(pd.DataFrame(fit.given_fouls, index=["0", "1", "2", "3+"]).T.to_string())
    LOG.info(pd.Series(fit.carded_per_start).to_string())


if __name__ == "__main__":
    main()
