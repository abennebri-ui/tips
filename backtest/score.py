"""Score fair probabilities against what happened.

Lines priced in the same match rise and fall together, so every standard
error here is computed with matches as the unit, not lines.

Pass mark (fixed before any result was seen):
  a bin passes if observed and predicted are within 2 points where it holds
  2,100 or more lines, otherwise within two standard errors;
  "do not trust" if any bin holding a tenth or more of the lines misses by
  more than 3 points; "trust" if every bin passes; otherwise "caution".
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from numpy.typing import NDArray

Array = NDArray[np.float64]

TRUST, CAUTION, DO_NOT_TRUST = "trust", "caution", "do not trust"
BIN_EDGES = tuple(np.round(np.arange(0.0, 1.01, 0.1), 1))
BIG_BIN = 2100
BIG_BIN_TOLERANCE = 2.0
FAIL_GAP = 3.0
FAIL_SHARE = 0.10
EPSILON = 1e-6
POINTS = 100.0


def clustered_se(residual: Array, groups: Array) -> float:
    """Standard error of the mean residual when rows in a group move together."""
    if len(residual) == 0:
        return float("nan")
    sums = pd.Series(np.asarray(residual, dtype=float)).groupby(np.asarray(groups)).sum()
    return float(np.sqrt((sums.to_numpy() ** 2).sum()) / len(residual))


def log_loss(p: Array, hit: Array) -> float:
    clipped = np.clip(np.asarray(p, dtype=float), EPSILON, 1 - EPSILON)
    outcome = np.asarray(hit, dtype=float)
    return float(-np.mean(outcome * np.log(clipped) + (1 - outcome) * np.log(1 - clipped)))


def brier(p: Array, hit: Array) -> float:
    return float(np.mean((np.asarray(p, dtype=float) - np.asarray(hit, dtype=float)) ** 2))


def _one(group: pd.DataFrame) -> dict[str, float]:
    p, hit = group["p"].to_numpy(float), group["hit"].to_numpy(float)
    residual = hit - p
    return {
        "n": len(group),
        "matches": group["match_id"].nunique(),
        "predicted": POINTS * float(p.mean()),
        "observed": POINTS * float(hit.mean()),
        "gap": POINTS * float(residual.mean()),
        "se": POINTS * clustered_se(residual, group["match_id"].to_numpy()),
        "log_loss": log_loss(p, hit),
        "brier": brier(p, hit),
    }


def summary(table: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """One line per group: predicted and observed in points, the gap and its error."""
    rows = [
        {**dict(zip(by, key if isinstance(key, tuple) else (key,), strict=True)), **_one(group)}
        for key, group in table.groupby(by, sort=True)
    ]
    return pd.DataFrame(rows)


def reliability(table: pd.DataFrame) -> pd.DataFrame:
    """Predicted against observed in ten probability bins; empty bins are left out."""
    edges = np.array(BIN_EDGES)
    index = np.clip(np.digitize(table["p"].to_numpy(float), edges[1:-1]), 0, len(edges) - 2)
    binned = table.assign(bin=[f"{edges[i]:.0%} to {edges[i + 1]:.0%}" for i in index], _i=index)
    out = summary(binned, ["_i", "bin"]).drop(columns="_i")
    return out.assign(share=out["n"] / len(table))


def bin_passes(row: pd.Series) -> bool:
    tolerance = BIG_BIN_TOLERANCE if row["n"] >= BIG_BIN else 2.0 * row["se"]
    return bool(abs(row["gap"]) <= tolerance)


def verdict(bins: pd.DataFrame) -> str:
    """Apply the pass mark to a reliability table."""
    failed = (bins["share"] >= FAIL_SHARE) & (bins["gap"].abs() > FAIL_GAP)
    if failed.any():
        return DO_NOT_TRUST
    return TRUST if all(bin_passes(row) for _, row in bins.iterrows()) else CAUTION
