"""Minutes constants: how often a starter finishes, when he leaves if he does
not, how far his own record should move that, and how long substitutes play.

Uses FBref logs from seasons in which all five leagues allowed five
substitutes. FBref caps minutes at 90, so "finishes" means 90 recorded minutes.

Run:  python -m measurement.minutes_tables [--max-season 2026]
"""

from __future__ import annotations

import argparse
import logging
from dataclasses import dataclass

import numpy as np
import pandas as pd

from measurement.data import OUTFIELD, load_player_matches

LOG = logging.getLogger("measurement.minutes_tables")

FIVE_SUB_ERA_FROM = 2023
EXIT_EDGES = (0, 45, 55, 60, 65, 70, 75, 80, 85, 89)
BENCH_EDGES = (0, 5, 10, 15, 20, 25, 30, 45, 89)
FINISH_SHRINK_GRID = (2.0, 5.0, 8.0, 12.0, 20.0, 30.0, 50.0, 100.0)
POSITIONS = OUTFIELD + ("GK",)
FULL_MATCH = 90


@dataclass(frozen=True)
class MinutesFit:
    starter: dict[str, dict[str, object]]
    bench: dict[str, dict[str, object]]
    finish_shrink_k: float
    starts: int
    sub_appearances: int
    seasons: str


def _binned(minutes: pd.Series, edges: tuple[int, ...]) -> tuple[list[float], list[float]]:
    """Mean minute and share of each bin (bins are (edge, next edge])."""
    bins = pd.cut(minutes, list(edges), include_lowest=True)
    grouped = minutes.groupby(bins, observed=True)
    share = grouped.size() / len(minutes)
    return [round(float(m), 1) for m in grouped.mean()], [round(float(s), 5) for s in share]


def _renormalise(probs: list[float]) -> list[float]:
    total = sum(probs)
    return [round(p / total, 6) for p in probs]


def starter_table(starts: pd.DataFrame) -> dict[str, dict[str, object]]:
    table: dict[str, dict[str, object]] = {}
    for position, group in starts.groupby("pg"):
        left = group.loc[group["Min"] < FULL_MATCH, "Min"]
        exit_minutes, exit_probs = _binned(left, EXIT_EDGES)
        table[str(position)] = {
            "p_full": round(float((group["Min"] >= FULL_MATCH).mean()), 4),
            "exit_minutes": exit_minutes,
            "exit_probs": _renormalise(exit_probs),
            "mean_minutes": round(float(group["Min"].mean()), 2),
            "starts": int(len(group)),
        }
    return table


def bench_table(subs: pd.DataFrame) -> dict[str, dict[str, object]]:
    table: dict[str, dict[str, object]] = {}
    for position, group in subs.groupby("pg"):
        minutes, probs = _binned(group["Min"].clip(upper=89), BENCH_EDGES)
        table[str(position)] = {
            "minutes": minutes,
            "probs": _renormalise(probs),
            "mean_minutes": round(float(group["Min"].mean()), 2),
            "appearances": int(len(group)),
        }
    return table


def finish_shrink(starts: pd.DataFrame, position_p_full: dict[str, float]) -> float:
    """Shrink constant for a player's own finish rate, by walk-forward log loss."""
    ordered = starts.sort_values(["date", "mid"])
    finished = (ordered["Min"] >= FULL_MATCH).astype(float)
    by_player = finished.groupby(ordered["pid"])
    prior_starts = by_player.cumcount().to_numpy(float)
    prior_full = (by_player.cumsum() - finished).to_numpy(float)
    base = ordered["pg"].map(position_p_full).to_numpy(float)
    outcome = finished.to_numpy()
    scores = {}
    for shrink_k in FINISH_SHRINK_GRID:
        p = np.clip((prior_full + shrink_k * base) / (prior_starts + shrink_k), 1e-4, 1 - 1e-4)
        scores[shrink_k] = float(-np.mean(outcome * np.log(p) + (1 - outcome) * np.log(1 - p)))
    return min(scores, key=lambda k: scores[k])


def measure(max_season: int) -> MinutesFit:
    table = load_player_matches("misc")
    era = table[
        (table["season"] >= FIVE_SUB_ERA_FROM)
        & (table["season"] <= max_season)
        & table["pg"].isin(POSITIONS)
        & (table["Min"] > 0)
    ]
    starts, subs = era[era["start"]], era[~era["start"]]
    starter = starter_table(starts)
    p_full = {position: float(row["p_full"]) for position, row in starter.items()}  # type: ignore[arg-type]
    return MinutesFit(
        starter=starter,
        bench=bench_table(subs),
        finish_shrink_k=finish_shrink(starts, p_full),
        starts=int(len(starts)),
        sub_appearances=int(len(subs)),
        seasons=f"season end years {FIVE_SUB_ERA_FROM} to {int(era['season'].max())}",
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--max-season", type=int, default=2026, help="last season end year used")
    fit = measure(parser.parse_args().max_season)
    LOG.info(
        "finish shrink k %s | starts %s | subs %s",
        fit.finish_shrink_k,
        fit.starts,
        fit.sub_appearances,
    )
    LOG.info(pd.DataFrame(fit.starter).T.to_string())
    LOG.info(pd.DataFrame(fit.bench).T.to_string())


if __name__ == "__main__":
    main()
