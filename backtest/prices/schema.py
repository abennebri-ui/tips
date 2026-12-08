"""The row format for pulled prices, and the check every row must pass.

One row per player, market and line in one match:

    match,team,stat,line,player,bet365,sky_bet,paddy_power,other,other_book

``match`` and ``team`` are StatsHub's names for the fixture ("Hull City v
Manchester United") and the player's team; ``player`` is his name as StatsHub
gives it (``match`` may be StatsHub's match id instead, which is what the join
reads). A bookmaker with no price is left blank. ``other`` is the best price
on offer anywhere, the owner's three bookmakers included, with that
bookmaker's name in ``other_book``. Nothing computed after the match
(averages, hit rates) is stored.
"""

from __future__ import annotations

import math
from pathlib import Path

import pandas as pd

COLUMNS = (
    "match",
    "team",
    "stat",
    "line",
    "player",
    "bet365",
    "sky_bet",
    "paddy_power",
    "other",
    "other_book",
)
PRICE_COLUMNS = ("bet365", "sky_bet", "paddy_power", "other")
STATS = ("shots", "sot", "fouls", "fouls_won", "tackles", "card")
MIN_PRICE, MAX_PRICE = 1.001, 101.0
KEY = ["match", "team", "stat", "line", "player"]


def _problems(row: pd.Series) -> list[str]:
    found = []
    if row["stat"] not in STATS:
        found.append(f"unknown stat {row['stat']!r}")
    line = row["line"]
    if not isinstance(line, (int, float)) or math.isnan(line) or line % 1 != 0.5:
        found.append(f"line {line!r} is not a half line")
    prices = [row[column] for column in PRICE_COLUMNS if not pd.isna(row[column])]
    if not prices:
        found.append("no price at all")
    if any(not MIN_PRICE <= float(price) <= MAX_PRICE for price in prices):
        found.append("a price outside 1.001 to 101")
    if pd.isna(row["other"]) != (pd.isna(row["other_book"]) or not str(row["other_book"]).strip()):
        found.append("other price and other_book must come together")
    for column in ("match", "team", "player"):
        if pd.isna(row[column]) or not str(row[column]).strip():
            found.append(f"missing {column}")
    return found


def validate(rows: pd.DataFrame) -> pd.DataFrame:
    """Return the rows unchanged if every one passes; otherwise say which fail and why."""
    missing = [column for column in COLUMNS if column not in rows.columns]
    if missing:
        raise ValueError(f"price rows are missing columns {missing}")
    bad = []
    for index, row in rows.iterrows():
        problems = _problems(row)
        if problems:
            bad.append(f"row {index}: {'; '.join(problems)}")
    duplicated = rows.duplicated(KEY, keep=False)
    if duplicated.any():
        bad.append(
            f"{int(duplicated.sum())} rows repeat the same match, team, stat, line and player"
        )
    if bad:
        shown = "\n".join(bad[:10])
        raise ValueError(f"{len(bad)} problems in the price rows:\n{shown}")
    return rows


def read(path: Path) -> pd.DataFrame:
    """Read one pulled file and check it."""
    rows = pd.read_csv(path)
    for column in PRICE_COLUMNS:
        rows[column] = pd.to_numeric(rows[column], errors="coerce")
    rows["line"] = pd.to_numeric(rows["line"], errors="coerce")
    return validate(rows[list(COLUMNS)])


def compare(first: pd.DataFrame, second: pd.DataFrame) -> pd.DataFrame:
    """Rows present in both pulls whose prices differ; empty means they agree."""
    merged = first.merge(second, on=KEY, suffixes=("_a", "_b"))
    differs = pd.Series(False, index=merged.index)
    for column in PRICE_COLUMNS:
        a, b = merged[f"{column}_a"], merged[f"{column}_b"]
        differs |= ~((a == b) | (a.isna() & b.isna()))
    return merged[differs]
