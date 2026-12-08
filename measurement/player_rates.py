"""Player constants: position rates, shrink constant, half-life, dispersion given
minutes, venue factors, and substitute rates.

For each stat every start is forecast from the player's earlier starts only
(at most his last 20, as a live scan sees), using the minutes he actually
played. Dispersion is measured around those forecasts, so it does not include
the spread that comes from varying minutes; the minutes distribution adds that
back at pricing time.

Run:  python -m measurement.player_rates [--max-season 2026]
"""

from __future__ import annotations

import argparse
import logging
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

from measurement.data import OUTFIELD, load_player_matches
from measurement.walk import fitted_dispersion, player_prior_rates, poisson_deviance

LOG = logging.getLogger("measurement.player_rates")

# stat name -> (FBref table, column)
PLAYER_STATS = {
    "shots": ("summary", "Sh"),
    "sot": ("summary", "SoT"),
    "tackles": ("summary", "Tkl"),
    "fouls": ("misc", "Fls"),
    "fouls_won": ("misc", "Fld"),
}
FIVE_SUB_ERA_FROM = 2023  # season end year; all five leagues allow five substitutes
HALF_LIVES = (5.0, 10.0, 15.0, 30.0, 1000.0)
SHRINK_GRID = (2.0, 3.0, 5.0, 8.0, 10.0, 15.0, 25.0, 40.0)
POSITIONS = OUTFIELD + ("GK",)


@dataclass(frozen=True)
class PlayerStatFit:
    stat: str
    shrink_k: float
    half_life: float
    dispersion: float
    dispersion_average_minutes: float
    venue_home: float
    venue_away: float
    position_per90: dict[str, float]
    replacement_per90: dict[str, float]
    sub_multiplier: dict[str, float]
    starts_scored: int
    deviance_position_only: float
    deviance_best: float
    seasons: str


def per90(frame: pd.DataFrame, column: str, by: str) -> dict[str, float]:
    grouped = frame.groupby(by)[[column, "Min"]].sum()
    rates = (grouped[column] / grouped["Min"] * 90).reindex(POSITIONS)
    return {position: round(float(rate), 4) for position, rate in rates.items() if rate == rate}


def venue_factors(starts: pd.DataFrame, column: str) -> tuple[float, float]:
    sums = starts.groupby("Home_Away")[[column, "Min"]].sum()
    rate = sums[column] / sums["Min"]
    ratio = float(rate["Home"] / rate["Away"])
    return round(float(np.sqrt(ratio)), 4), round(float(1 / np.sqrt(ratio)), 4)


def _forecast(
    starts: pd.DataFrame, rates: pd.DataFrame, prior: np.ndarray, shrink_k: float
) -> np.ndarray:
    exposure = rates["exposure"].to_numpy()
    blended = (exposure * rates["own"].to_numpy() + shrink_k * prior) / (exposure + shrink_k)
    return np.asarray(blended * starts["Min"].to_numpy() / 90.0, dtype=float)


def _sweep(
    starts: pd.DataFrame, column: str, prior: np.ndarray, scored: np.ndarray
) -> tuple[float, float, float, pd.DataFrame]:
    """Best (half-life, shrink constant) by out-of-sample deviance on the scored rows."""
    observed = starts[column].to_numpy(float)[scored]
    best: tuple[float, float, float, pd.DataFrame] | None = None
    for half_life in HALF_LIVES:
        rates = player_prior_rates(starts, column, half_life)
        for shrink_k in SHRINK_GRID:
            score = poisson_deviance(observed, _forecast(starts, rates, prior, shrink_k)[scored])
            if best is None or score < best[2]:
                best = (half_life, shrink_k, score, rates)
    assert best is not None
    return best


def _seasons_label(starts: pd.DataFrame, scored: np.ndarray) -> str:
    """Which seasons were scored, and how far back the players' histories reach."""
    seasons = starts["season"]
    first_scored, last = int(seasons[scored].min()), int(seasons.max())
    label = f"season end years {first_scored} to {last}"
    first = int(seasons.min())
    return label if first == first_scored else f"{label} (history from {first})"


def fit_stat(stat: str, max_season: int) -> PlayerStatFit:
    kind, column = PLAYER_STATS[stat]
    table = load_player_matches(kind)
    table = table[(table["season"] <= max_season) & table["pg"].isin(POSITIONS)]
    era = table[table["season"] >= FIVE_SUB_ERA_FROM]
    starts = table[table["start"]].sort_values(["date", "mid"]).reset_index(drop=True)
    era_starts, era_subs = era[era["start"]], era[~era["start"]]
    position_rates = per90(era_starts, column, "pg")
    prior = starts["pg"].map(position_rates).to_numpy(float)
    scored = (starts["season"] >= FIVE_SUB_ERA_FROM).to_numpy() & (starts["Min"] > 0).to_numpy()
    half_life, shrink_k, deviance, rates = _sweep(starts, column, prior, scored)
    forecast = _forecast(starts, rates, prior, shrink_k)
    observed = starts[column].to_numpy(float)
    minutes = starts["Min"].to_numpy(float)
    usual_minutes = starts["pg"].map(era_starts.groupby("pg")["Min"].mean()).to_numpy(float)
    average_minutes_forecast = forecast / np.clip(minutes, 1e-9, None) * usual_minutes
    sub_rates = per90(era_subs, column, "pg")
    venue = venue_factors(era_starts, column)
    return PlayerStatFit(
        stat=stat,
        shrink_k=shrink_k,
        half_life=half_life,
        dispersion=fitted_dispersion(observed[scored], forecast[scored]),
        dispersion_average_minutes=fitted_dispersion(
            observed[scored], average_minutes_forecast[scored]
        ),
        venue_home=venue[0],
        venue_away=venue[1],
        position_per90=position_rates,
        replacement_per90=per90(era_subs, column, "slot_pg"),
        sub_multiplier={
            position: round(sub_rates[position] / position_rates[position], 3)
            for position in sub_rates
            if position_rates.get(position, 0) > 0
        },
        starts_scored=int(scored.sum()),
        deviance_position_only=round(
            poisson_deviance(observed[scored], (prior * minutes / 90)[scored]), 4
        ),
        deviance_best=round(deviance, 4),
        seasons=_seasons_label(starts, scored),
    )


def measure(max_season: int) -> dict[str, PlayerStatFit]:
    return {stat: fit_stat(stat, max_season) for stat in PLAYER_STATS}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--max-season", type=int, default=2026, help="last season end year used")
    args = parser.parse_args()
    for fit in measure(args.max_season).values():
        LOG.info(pd.Series(asdict(fit)).to_string())
        LOG.info("")


if __name__ == "__main__":
    main()
