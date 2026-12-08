"""The margin in the best price on offer, and the weight the market deserves.

A one-sided price has no other side to read the margin from. Here it is
measured against results as a single power: market chance = implied chance
raised to the power, which takes proportionally more off long prices than
short ones (what the price bands showed). The market weight is then refitted
with that market chance. Both come with an interval from resampling matches.

These are measurements on the whole price sample, not a forecast test: the
figures have seen the lines they describe. The power is fitted to the best
price with every bookmaker in; the gate applies it to the best price at the
other bookmakers, which is the same or a little lower.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from backtest import score

NEEDED = ["match_id", "best", "p", "hit"]
POWER_GRID = tuple(np.round(np.arange(0.90, 1.3001, 0.005), 3))
WEIGHT_GRID = tuple(np.round(np.arange(0.0, 1.001, 0.01), 2))
RESAMPLES = 400
SEED = 20261208
INTERVAL = (2.5, 97.5)
EDGE = 1e-6

Array = np.ndarray


def power_chance(best: Array, power: float) -> Array:
    """The chance the best price implies once the margin is taken off as a power."""
    return np.clip((1.0 / np.asarray(best, dtype=float)) ** power, EDGE, 1.0 - EDGE)


def fit_power(best: Array, hit: Array) -> float:
    """The power that best describes how often the best price landed (lowest log loss)."""
    losses = [score.log_loss(power_chance(best, power), hit) for power in POWER_GRID]
    return float(POWER_GRID[int(np.argmin(losses))])


def fit_weight(market: Array, model: Array, hit: Array) -> float:
    """The weight on the market chance, against the model's, with the lowest log loss."""
    losses = [
        score.log_loss(weight * market + (1.0 - weight) * model, hit) for weight in WEIGHT_GRID
    ]
    return float(WEIGHT_GRID[int(np.argmin(losses))])


def _fit(best: Array, model: Array, hit: Array) -> tuple[float, float]:
    power = fit_power(best, hit)
    return power, fit_weight(power_chance(best, power), model, hit)


def _resamples(match_ids: Array) -> list[Array]:
    """Row positions for each resample: whole matches drawn with replacement."""
    rng = np.random.default_rng(SEED)
    matches = np.unique(match_ids)
    rows = {match: np.flatnonzero(match_ids == match) for match in matches}
    return [
        np.concatenate([rows[match] for match in rng.choice(matches, len(matches))])
        for _ in range(RESAMPLES)
    ]


def _interval(values: list[float]) -> list[float]:
    low, high = np.percentile(values, INTERVAL)
    return [round(float(low), 3), round(float(high), 3)]


def measure(lines: pd.DataFrame) -> dict[str, object]:
    """The anchor power and market weight on these lines, each with a 95% interval."""
    if lines[NEEDED].isna().any().any():
        raise ValueError("a match, best price, chance or outcome is missing from the lines")
    match_ids = lines["match_id"].to_numpy()
    if len(np.unique(match_ids)) < 2:
        raise ValueError("need lines from at least two matches to measure the anchor")
    best, model, hit = (lines[column].to_numpy(float) for column in ("best", "p", "hit"))
    power, weight = _fit(best, model, hit)
    if power in (POWER_GRID[0], POWER_GRID[-1]):
        raise ValueError(f"the fitted power {power} is at the edge of the range searched")
    again = [_fit(best[rows], model[rows], hit[rows]) for rows in _resamples(match_ids)]
    return {
        "anchor_power": power,
        "anchor_power_interval": _interval([fit[0] for fit in again]),
        "market_weight": weight,
        "market_weight_interval": _interval([fit[1] for fit in again]),
        "lines": len(lines),
        "matches": len(np.unique(match_ids)),
    }
