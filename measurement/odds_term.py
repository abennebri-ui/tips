"""Team constants: venue factors, shrink constants, the match-odds term and dispersion.

For each team stat the script builds the walk-forward base mean exactly as the
library does, picks the shrink constants that forecast best on the training
seasons, then fits

    log(mean) = log(league avg) + c + w*log(base / league avg)
                + b_sup*supremacy + b_total*(P(over 2.5) - 0.5)

It prints out-of-sample deviance for three models (league and venue only, base,
base plus odds) and returns the coefficients fitted on every season allowed.

Run:  python -m measurement.odds_term [--max-season 2025]
"""

from __future__ import annotations

import argparse
import logging
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm

from measurement.data import TEAM_STATS, load_team_matches
from measurement.walk import pearson_dispersion, poisson_deviance, shrink, team_prior_ratios

LOG = logging.getLogger("measurement.odds_term")

# Recency half-lives, in matches, from the research (prop_modelling_methods.md section 12):
# 10-20 for shots and fouls, 20-40 for corners and cards.
HALF_LIFE = {"shots": 15.0, "sot": 15.0, "corners": 30.0, "fouls": 15.0, "yellows": 30.0}
SHRINK_GRID = (3.0, 5.0, 7.0, 10.0, 14.0, 20.0, 30.0, 45.0)
FIRST_FIT_SEASON = 2014
LAST_TRAIN_SEASON = 2020
VENUE_FROM_SEASON = 2021
MIN_PRIOR_SAMPLE = 3.0
RATIO_BOUNDS = (0.2, 5.0)


@dataclass(frozen=True)
class TeamStatFit:
    stat: str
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
    test_rows: int
    deviance_venue_only: float
    deviance_base: float
    deviance_with_odds: float
    fit_seasons: str


def venue_factors(table: pd.DataFrame, stat: str, max_season: int) -> tuple[float, float]:
    """Symmetric home and away factors: square root of the home/away ratio."""
    recent = table[(table["season"] >= VENUE_FROM_SEASON) & (table["season"] <= max_season)]
    ratio = (
        recent.loc[recent["home"] == 1, stat].mean() / recent.loc[recent["home"] == 0, stat].mean()
    )
    return float(np.sqrt(ratio)), float(1 / np.sqrt(ratio))


def _base(frame: pd.DataFrame, k_for: float, k_against: float) -> np.ndarray:
    return np.asarray(
        frame["lm"]
        * frame["venue"]
        * shrink(frame["r_for"].to_numpy(), frame["n_for"].to_numpy(), k_for)
        * shrink(frame["opp_r_ag"].to_numpy(), frame["opp_n_ag"].to_numpy(), k_against),
        dtype=float,
    )


def _best_shrink(train: pd.DataFrame, stat: str) -> tuple[float, float]:
    scores = {
        (kf, ka): poisson_deviance(train[stat].to_numpy(float), _base(train, kf, ka))
        for kf in SHRINK_GRID
        for ka in SHRINK_GRID
    }
    return min(scores, key=lambda pair: scores[pair])


def _design(frame: pd.DataFrame, base: np.ndarray) -> np.ndarray:
    relative = np.clip(base / frame["lm"].to_numpy(), *RATIO_BOUNDS)
    return np.column_stack(
        [np.ones(len(frame)), np.log(relative), frame["sup"], frame["pover"] - 0.5]
    )


def _fit_odds(frame: pd.DataFrame, stat: str, base: np.ndarray) -> np.ndarray:
    model = sm.GLM(
        frame[stat].to_numpy(float),
        _design(frame, base),
        family=sm.families.Poisson(),
        offset=np.log(frame["lm"].to_numpy()),
    )
    return np.asarray(model.fit().params, dtype=float)


def _predict(frame: pd.DataFrame, base: np.ndarray, params: np.ndarray) -> np.ndarray:
    return np.asarray(frame["lm"].to_numpy() * np.exp(_design(frame, base) @ params), dtype=float)


def prepare(
    table: pd.DataFrame,
    stat: str,
    venue: tuple[float, float],
    half_life: float | None = None,
    window: int = 50,
) -> pd.DataFrame:
    """Attach league mean, venue factor and both sides' prior ratios to each row.

    The half-life defaults to the stat's own; a very long one with a short
    window gives the flat average over a team's last few matches.
    """
    weight = HALF_LIFE[stat] if half_life is None else half_life
    ratios = team_prior_ratios(table, stat, venue[0], venue[1], weight, window)
    frame = pd.concat([table, ratios], axis=1)
    frame["lm"] = frame.groupby(["lg", "season"])[stat].transform("mean")
    frame["venue"] = np.where(frame["home"] == 1, venue[0], venue[1])
    opponent = frame[["mid", "team", "r_ag", "n_ag"]].rename(
        columns={"team": "opp", "r_ag": "opp_r_ag", "n_ag": "opp_n_ag"}
    )
    frame = frame.merge(opponent, on=["mid", "opp"], how="left", validate="one_to_one")
    usable = (
        (frame["n_for"] >= MIN_PRIOR_SAMPLE)
        & (frame["opp_n_ag"] >= MIN_PRIOR_SAMPLE)
        & frame["sup"].notna()
        & frame["pover"].notna()
        & (frame["season"] >= FIRST_FIT_SEASON)
    )
    return frame[usable].reset_index(drop=True)


def fit_stat(table: pd.DataFrame, stat: str, max_season: int) -> TeamStatFit:
    venue = venue_factors(table, stat, max_season)
    frame = prepare(table[table["season"] <= max_season], stat, venue)
    train = frame[frame["season"] <= LAST_TRAIN_SEASON]
    test = frame[frame["season"] > LAST_TRAIN_SEASON]
    k_for, k_against = _best_shrink(train, stat)
    train_params = _fit_odds(train, stat, _base(train, k_for, k_against))
    observed, test_base = test[stat].to_numpy(float), _base(test, k_for, k_against)
    params = _fit_odds(frame, stat, _base(frame, k_for, k_against))
    fitted = _predict(frame, _base(frame, k_for, k_against), params)
    recent = (frame["season"] > LAST_TRAIN_SEASON).to_numpy()
    return TeamStatFit(
        stat=stat,
        venue_home=round(venue[0], 4),
        venue_away=round(venue[1], 4),
        shrink_k_for=k_for,
        shrink_k_against=k_against,
        half_life=HALF_LIFE[stat],
        dispersion=round(
            pearson_dispersion(frame[stat].to_numpy(float)[recent], fitted[recent]), 3
        ),
        odds_c=round(float(params[0]), 4),
        odds_w=round(float(params[1]), 4),
        odds_sup=round(float(params[2]), 4),
        odds_total=round(float(params[3]), 4),
        test_rows=len(test),
        deviance_venue_only=round(
            poisson_deviance(observed, (test["lm"] * test["venue"]).to_numpy()), 4
        ),
        deviance_base=round(poisson_deviance(observed, test_base), 4),
        deviance_with_odds=round(
            poisson_deviance(observed, _predict(test, test_base, train_params)), 4
        ),
        fit_seasons=f"{FIRST_FIT_SEASON}/{FIRST_FIT_SEASON + 1 - 2000} to "
        f"{max_season}/{max_season + 1 - 2000}",
    )


def measure(max_season: int) -> dict[str, TeamStatFit]:
    table = load_team_matches()
    return {stat: fit_stat(table, stat, max_season) for stat in TEAM_STATS}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--max-season", type=int, default=2025, help="last season start year used")
    args = parser.parse_args()
    fits = measure(args.max_season)
    LOG.info(pd.DataFrame([asdict(fit) for fit in fits.values()]).to_string(index=False))


if __name__ == "__main__":
    main()
