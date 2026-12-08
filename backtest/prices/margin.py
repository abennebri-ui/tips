"""How much margin each bookmaker's over price carried, judged on results.

The margin is the chance the price implies (1 / price) less how often the bet
landed, in percentage points. No two-way market is needed, which matters
because the player markets are quoted over-only.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from backtest import score

BANDS = ((1.0, 1.5), (1.5, 2.0), (2.0, 3.0), (3.0, 1000.0))
COLUMNS = ["n", "matches", "implied", "observed", "margin", "se", "overround"]


def band_label(price: float) -> str:
    """The price band a decimal price falls in."""
    for low, high in BANDS:
        if low <= price < high:
            return f"{low:g} to {high:g}" if high < 1000 else f"{low:g} and over"
    raise ValueError(f"price {price!r} is missing or below 1")


def with_band(bets: pd.DataFrame) -> pd.DataFrame:
    """The bets with a ``band`` column for their price."""
    return bets.assign(band=bets["price"].map(band_label))


def margin_table(bets: pd.DataFrame, by: list[str], price: str = "price") -> pd.DataFrame:
    """Implied chance against results per group; errors treat a match as one unit.

    ``overround`` is implied over observed, less one: the share by which the
    price is shorter than a fair one.
    """
    implied = bets.assign(p=1.0 / bets[price])
    table = score.summary(implied, by).rename(columns={"predicted": "implied"})
    table = table.assign(
        margin=-table["gap"],
        overround=np.where(
            table["observed"] > 0, table["implied"] / table["observed"] - 1.0, np.nan
        ),
    )
    return table[[*by, *COLUMNS]]
