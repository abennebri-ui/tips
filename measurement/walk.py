"""Walk-forward helpers: what was known before each match, computed in bulk.

These repeat the library's recency-weighted sums in array form so that whole
seasons can be scored quickly. Tests check them against the library functions.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray
from scipy.stats import nbinom, poisson

Array = NDArray[np.float64]


def prior_weighted_sums(values: Array, half_life: float, window: int) -> Array:
    """For each position i, the recency-weighted sum of the up-to-window values before i."""
    if window < 1:
        raise ValueError("window must be at least 1")
    padded = np.concatenate([np.zeros(window), np.asarray(values, dtype=float)])
    views = sliding_window_view(padded, window)[: len(values)]
    weights = 0.5 ** (np.arange(window)[::-1] / half_life)
    return np.asarray(views @ weights, dtype=np.float64)


def poisson_deviance(observed: Array, expected: Array) -> float:
    """Mean Poisson deviance; lower is a better forecast."""
    mu = np.clip(expected, 1e-9, None)
    safe = np.where(observed > 0, observed, 1.0)
    term = np.where(observed > 0, observed * np.log(safe / mu), 0.0)
    return float(2 * np.mean(term - (observed - mu)))


def pearson_dispersion(observed: Array, expected: Array) -> float:
    """Variance over mean around the forecasts (1 is Poisson)."""
    mu = np.clip(expected, 1e-9, None)
    return float(np.mean((observed - mu) ** 2 / mu))


def fitted_dispersion(observed: Array, expected: Array) -> float:
    """Dispersion (variance over mean) that maximises the likelihood of the counts
    around the forecasts. Less swayed by a few tiny forecasts than the Pearson figure."""
    mu = np.clip(expected, 1e-6, None)
    grid = np.round(np.arange(1.0, 2.51, 0.01), 2)
    scores = [
        (
            poisson.logpmf(observed, mu).sum()
            if phi <= 1.0
            else nbinom.logpmf(observed, mu / (phi - 1.0), 1.0 / phi).sum()
        )
        for phi in grid
    ]
    return float(grid[int(np.argmax(scores))])


def team_prior_ratios(
    table: pd.DataFrame,
    stat: str,
    venue_home: float,
    venue_away: float,
    half_life: float,
    window: int = 50,
) -> pd.DataFrame:
    """Per team-match: raw 'made' and 'conceded' ratios and their weighted samples,
    built only from that team's earlier matches in the same division."""
    size = len(table)
    r_for, r_ag, sample = np.ones(size), np.ones(size), np.zeros(size)
    league_avg = table.groupby(["lg", "season"])[stat].transform("mean").to_numpy()
    own_venue = np.where(table["home"] == 1, venue_home, venue_away)
    other_venue = np.where(table["home"] == 1, venue_away, venue_home)
    made, conceded = table[stat].to_numpy(float), table[stat + "_ag"].to_numpy(float)
    ones = np.ones(size)
    for index in table.groupby(["lg", "team"], sort=False).indices.values():
        sums = {
            name: prior_weighted_sums(values[index], half_life, window)
            for name, values in (
                ("made", made),
                ("conceded", conceded),
                ("own", own_venue),
                ("other", other_venue),
                ("n", ones),
            )
        }
        avg, seen = league_avg[index], sums["n"] > 0
        with np.errstate(divide="ignore", invalid="ignore"):
            r_for[index] = np.where(seen, sums["made"] / (avg * sums["own"]), 1.0)
            r_ag[index] = np.where(seen, sums["conceded"] / (avg * sums["other"]), 1.0)
        sample[index] = sums["n"]
    return pd.DataFrame(
        {"r_for": r_for, "n_for": sample, "r_ag": r_ag, "n_ag": sample}, index=table.index
    )


def shrink(ratio: Array, sample: Array, shrink_k: float) -> Array:
    return np.asarray(1.0 + (sample / (sample + shrink_k)) * (ratio - 1.0), dtype=np.float64)


def player_prior_rates(
    starts: pd.DataFrame, stat: str, half_life: float, window: int = 20
) -> pd.DataFrame:
    """Per player-start: his recency-weighted count per 90 over earlier starts and the
    weighted number of 90s behind it. ``starts`` must be starters only, in date order."""
    size = len(starts)
    own, exposure = np.zeros(size), np.zeros(size)
    minutes, counts = starts["Min"].to_numpy(float), starts[stat].to_numpy(float)
    for index in starts.groupby("pid", sort=False).indices.values():
        weighted_minutes = prior_weighted_sums(minutes[index], half_life, window)
        weighted_counts = prior_weighted_sums(counts[index], half_life, window)
        played = weighted_minutes / 90.0
        with np.errstate(divide="ignore", invalid="ignore"):
            own[index] = np.where(played > 0, weighted_counts / played, 0.0)
        exposure[index] = played
    return pd.DataFrame({"own": own, "exposure": exposure}, index=starts.index)
