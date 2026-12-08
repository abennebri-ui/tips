"""How much accuracy is lost by using a flat average over a team's last N matches.

StatsHub returns a team's totals over its last N league games but not the
match-by-match rows, so the live skill cannot recency-weight. This scores the
shipped team constants on the test seasons with the measured recency-weighted
ratios and with flat averages over the last 10, 20, 30 and 50 matches.

Run:  python -m measurement.window_check [--max-season 2025]
"""

from __future__ import annotations

import argparse
import logging

import numpy as np
import pandas as pd

from fairprice import constants as shipped
from fairprice.team_mean import TeamStatConstants
from measurement import odds_term
from measurement.data import TEAM_STATS, load_team_matches
from measurement.walk import poisson_deviance

LOG = logging.getLogger("measurement.window_check")

FLAT = 1e9  # a half-life this long weights every match in the window equally
FLAT_WINDOWS = (10, 20, 30, 50)
COLUMNS = ("stat", "window", "rows", "deviance_base", "deviance_with_odds", "forecast_over_actual")


def score(
    table: pd.DataFrame,
    stat: str,
    constants: TeamStatConstants,
    half_life: float | None,
    window: int,
) -> tuple[int, float, float, float]:
    """Test rows, deviance without and with the odds term, and forecast over actual."""
    venue = (constants.venue_home, constants.venue_away)
    frame = odds_term.prepare(table, stat, venue, half_life, window)
    test = frame[frame["season"] > odds_term.LAST_TRAIN_SEASON]
    base = odds_term._base(test, constants.shrink_k_for, constants.shrink_k_against)
    params = np.array(
        [constants.odds_c, constants.odds_w, constants.odds_sup, constants.odds_total]
    )
    forecast = odds_term._predict(test, base, params)
    observed = test[stat].to_numpy(float)
    return (
        len(test),
        round(poisson_deviance(observed, base), 4),
        round(poisson_deviance(observed, forecast), 4),
        round(float(forecast.mean() / observed.mean()), 4),
    )


def compare(max_season: int) -> pd.DataFrame:
    team_constants = shipped.load().team
    table = load_team_matches()
    table = table[table["season"] <= max_season]
    rows = []
    for stat in TEAM_STATS:
        rows.append(
            (stat, "recency-weighted 50", *score(table, stat, team_constants[stat], None, 50))
        )
        for window in FLAT_WINDOWS:
            result = score(table, stat, team_constants[stat], FLAT, window)
            rows.append((stat, f"flat last {window}", *result))
    return pd.DataFrame(rows, columns=list(COLUMNS))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--max-season", type=int, default=2025)
    LOG.info("%s", compare(parser.parse_args().max_season).to_string(index=False))


if __name__ == "__main__":
    main()
