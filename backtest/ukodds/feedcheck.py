"""Check the feed against the StatsHub price archive of milestone 3.

For the same match, player, stat, line and book, how often the feed's price at
each snapshot equals the archive's. The offset that agrees most is the best
guess at when StatsHub stored its prices, which milestone 3 could not date.
Players are matched on the normalised name; rows that do not meet are counted
as not compared.
"""

from __future__ import annotations

import pandas as pd

from backtest.prices.join import match_teams
from backtest.prices.names import normalise
from backtest.ukodds.link import team_code

ARCHIVE_BOOKS = {"bet365": "Bet365", "sky_bet": "Sky Bet", "paddy_power": "Paddy Power"}
SAME_PRICE = 0.005
KEY = ["home_code", "away_code", "who", "stat", "line", "book"]


def _archive_long(archive: pd.DataFrame) -> pd.DataFrame:
    codes = archive["match"].map(match_teams)
    long = archive.assign(
        home_code=codes.str[0], away_code=codes.str[1], who=archive["player"].map(normalise)
    ).melt(
        id_vars=["home_code", "away_code", "who", "stat", "line"],
        value_vars=list(ARCHIVE_BOOKS),
        var_name="book",
        value_name="archived",
    )
    return long.dropna(subset=["archived"]).assign(book=lambda t: t["book"].map(ARCHIVE_BOOKS))


def agreement(archive: pd.DataFrame, feed: pd.DataFrame) -> pd.DataFrame:
    """Per offset and book: archive prices, how many the feed also has, how many agree."""
    stored = _archive_long(archive)
    feed = feed.assign(
        home_code=feed["home"].map(team_code),
        away_code=feed["away"].map(team_code),
        who=feed["name"].map(normalise),
    )
    rows = []
    for offset, here in feed.groupby("offset", sort=False):
        both = stored.merge(here[[*KEY, "price"]], on=KEY, how="left")
        both = both.assign(
            compared=both["price"].notna(),
            agree=(both["price"] - both["archived"]).abs() < SAME_PRICE,
        )
        for book, group in both.groupby("book"):
            compared = int(group["compared"].sum())
            agree = int(group["agree"].sum())
            rows.append(
                {
                    "offset": offset,
                    "book": book,
                    "archive prices": len(group),
                    "compared": compared,
                    "agree": agree,
                    "share": round(agree / compared, 4) if compared else None,
                }
            )
    return pd.DataFrame(rows)
