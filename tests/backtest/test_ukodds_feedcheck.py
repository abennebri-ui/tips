"""The feed checked against the StatsHub price archive."""

from __future__ import annotations

import pandas as pd
import pytest

from backtest.ukodds import feedcheck

pytestmark = pytest.mark.unit


def _archive() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "match": ["everton-v-fulham.0abc", "everton-v-fulham.0abc"],
            "team": ["Everton", "Fulham"],
            "stat": ["shots", "fouls"],
            "line": [1.5, 0.5],
            "player": ["Thierno Barry", "Kenny Tete"],
            "bet365": [2.0, None],
            "sky_bet": [2.1, 1.25],
            "paddy_power": [None, 1.3],
            "other": [2.1, 1.3],
            "other_book": ["Sky Bet", "Paddy Power"],
        }
    )


def _feed(offset: str, bet365: float) -> pd.DataFrame:
    rows = [
        ("Thierno Barry", "shots", 1.5, "Bet365", bet365),
        ("Thierno Barry", "shots", 1.5, "Sky Bet", 2.1),
        ("Kenny Tete", "fouls", 0.5, "Sky Bet", 1.25),
        ("Kenny Tete", "fouls", 0.5, "Paddy Power", 1.4),
        ("Someone Else", "fouls", 0.5, "Paddy Power", 1.4),
    ]
    return pd.DataFrame(rows, columns=["name", "stat", "line", "book", "price"]).assign(
        home="Everton", away="Fulham", offset=offset
    )


def test_agreement_is_counted_book_by_book_at_each_offset() -> None:
    feed = pd.concat([_feed("40 minutes", 2.0), _feed("3 hours", 1.9)])

    table = feedcheck.agreement(_archive(), feed).set_index(["offset", "book"])

    assert table.loc[("40 minutes", "Bet365"), "compared"] == 1
    assert table.loc[("40 minutes", "Bet365"), "agree"] == 1
    assert table.loc[("3 hours", "Bet365"), "agree"] == 0
    assert table.loc[("40 minutes", "Paddy Power"), "agree"] == 0
    assert table.loc[("40 minutes", "Sky Bet"), "share"] == 1.0


def test_archive_rows_the_feed_lacks_are_reported_as_coverage() -> None:
    table = feedcheck.agreement(_archive(), _feed("40 minutes", 2.0))

    assert table["archive prices"].sum() == 4 and table["compared"].sum() == 4
