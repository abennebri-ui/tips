"""Choose the gate setting by the rule fixed before any price was pulled.

The skill's final chance is a blend: weight x market chance + (1 - weight) x
model chance, and a bet passes when price x final chance - 1 reaches the
threshold. Two settings were on the table (40% market weight with a 3%
threshold, 20% with 5%). The rule:

  1. fit the market weight on the first half of the price sample;
  2. take whichever setting sits nearer the fitted weight;
  3. accept it only if, on the second half, the bets it passes land at least
     as often as their final chance less two standard errors.

The market chance is the best price on offer anywhere with an assumed margin
removed, as in step 9 of the skill (which uses the second-best price; the best
price is what was recorded, and it makes the market chance slightly lower).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from backtest import score

BET_KEY = ["match_id", "player", "stat", "line"]
NEEDED = ["price", "best", "p", "hit"]
WEIGHT_GRID = tuple(np.round(np.arange(0.0, 1.001, 0.01), 2))


@dataclass(frozen=True)
class Setting:
    market_weight: float
    threshold: float

    @property
    def label(self) -> str:
        return f"{self.market_weight:.0%} market weight, {self.threshold:.0%} threshold"


CANDIDATES = (Setting(0.4, 0.03), Setting(0.2, 0.05))


def market_chance(best_price: pd.Series, margin: float) -> pd.Series:
    """The chance the top of the market implies once the assumed margin is removed."""
    if not 0 <= margin < 1:
        raise ValueError(f"margin must be between 0 and 1, got {margin!r}")
    return ((1.0 / best_price) * (1.0 - margin)).clip(upper=1.0)


def final_chance(bets: pd.DataFrame, weight: float, margin: float) -> pd.Series:
    """The blend the skill bets on: weight on the market, the rest on the model."""
    return weight * market_chance(bets["best"], margin) + (1.0 - weight) * bets["p"]


def one_per_line(bets: pd.DataFrame) -> pd.DataFrame:
    """The best price among the owner's bookmakers for each player line.

    Equal prices go to the bookmaker first in the alphabet, so the choice (and
    with it the settlement rule that judges the bet) does not depend on row order.
    """
    ordered = bets.sort_values(["price", "book"], ascending=[False, True], kind="stable")
    return ordered.drop_duplicates(BET_KEY).sort_values(["date", *BET_KEY])


def fit_weight(bets: pd.DataFrame, margin: float) -> float:
    """The market weight that best describes what happened (lowest log loss)."""
    if bets.empty:
        raise ValueError("no bets to fit the market weight on")
    if bets[NEEDED].isna().any().any():
        raise ValueError("a price, best price, chance or outcome is missing from the bets")
    hit = bets["hit"].to_numpy(float)
    losses = [
        score.log_loss(final_chance(bets, weight, margin).to_numpy(float), hit)
        for weight in WEIGHT_GRID
    ]
    return float(WEIGHT_GRID[int(np.argmin(losses))])


def nearest(weight: float) -> Setting:
    """The candidate whose market weight is closer; the first listed wins a tie."""
    return min(CANDIDATES, key=lambda setting: abs(setting.market_weight - weight))


def passed(bets: pd.DataFrame, setting: Setting, margin: float) -> pd.DataFrame:
    """The bets the setting would have let through, with their final chance and edge."""
    final = final_chance(bets, setting.market_weight, margin)
    edge = bets["price"] * final - 1.0
    return bets.assign(final=final, edge=edge)[edge >= setting.threshold]


def check(bets: pd.DataFrame) -> dict[str, float | bool]:
    """Did the passed bets land as often as their final chance said (less two errors)?

    Bets from a single match cannot be judged and are not accepted.
    """
    if bets.empty:
        return {"n": 0, "matches": 0, "accepted": False}
    hit, final = bets["hit"].to_numpy(float), bets["final"].to_numpy(float)
    se = score.clustered_se(hit - final, bets["match_id"].to_numpy())
    returned = hit * bets["price"].to_numpy(float) - 1.0
    return {
        "n": len(bets),
        "matches": int(bets["match_id"].nunique()),
        "expected": score.POINTS * float(final.mean()),
        "observed": score.POINTS * float(hit.mean()),
        "se": score.POINTS * se,
        "return_per_pound": float(returned.mean()),
        "return_se": score.clustered_se(returned, bets["match_id"].to_numpy()),
        "accepted": bool(np.isfinite(se) and hit.mean() >= final.mean() - 2.0 * se),
    }


def halves(bets: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Earlier and later matches, split by kick-off order at the middle match."""
    order = bets.drop_duplicates("match_id").sort_values(["date", "match_id"])["match_id"]
    first = set(order.iloc[: len(order) // 2])
    early = bets["match_id"].isin(first)
    return bets[early], bets[~early]


def decide(bets: pd.DataFrame, margin: float) -> dict[str, object]:
    """Apply the three-step rule; every candidate's second-half record is kept."""
    lines = one_per_line(bets)
    first, second = halves(lines)
    weight = fit_weight(first, margin)
    chosen = nearest(weight)
    record = {setting.label: check(passed(second, setting, margin)) for setting in CANDIDATES}
    return {
        "fitted_weight": weight,
        "chosen": chosen.label,
        "accepted": bool(record[chosen.label]["accepted"]),
        "second_half": record,
        "first_half_lines": len(first),
        "second_half_lines": len(second),
    }
