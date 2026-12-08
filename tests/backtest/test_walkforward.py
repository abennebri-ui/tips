"""The walk-forward run end to end on a small made-up league."""

import pandas as pd
import pytest

from backtest import walkforward
from backtest.lineup_positions import assign_groups
from backtest.outcomes import with_carry_over
from fairprice import constants as shipped

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def players(league_players) -> pd.DataFrame:
    return with_carry_over(assign_groups(league_players))


@pytest.fixture(scope="module")
def table(league_results, players) -> pd.DataFrame:
    late = frozenset(league_results[league_results["season"] == 2027].tail(4)["match_id"])
    return walkforward.run(league_results, players, shipped.load(), only=late)


def test_every_model_and_both_kinds_are_priced(table) -> None:
    assert set(table["model"]) == {"new", "new_no_odds", "new_no_factor", "v4", "position"}
    assert set(table["kind"]) == {"own", "carry"}
    assert table["p"].between(0, 1).all()


def test_outcome_is_the_count_against_the_line(table) -> None:
    assert ((table["count"] > table["line"]).astype(int) == table["hit"]).all()


def test_carry_over_is_priced_for_starters_only(table) -> None:
    assert table[table["kind"] == "carry"]["started"].all()
    bench = table[~table["started"]]
    assert set(bench["model"]) == {"new", "new_no_odds", "new_no_factor"}


def test_prices_do_not_change_when_later_matches_change(league_results, players) -> None:
    # Arrange: price one match, then rewrite everything that happened after it
    target = league_results[league_results["season"] == 2027].iloc[20]
    known = league_results[league_results["date"] <= target["date"]]
    later = players["date"] > target["date"]
    altered = players.copy()
    altered.loc[later, ["shots", "sot", "fouls", "fouls_won", "minutes"]] = 45.0

    # Act
    only = frozenset([target["match_id"]])
    first = walkforward.run(known, players, shipped.load(), only=only)
    second = walkforward.run(known, altered, shipped.load(), only=only)

    # Assert
    keys = ["match_id", "player", "stat", "kind", "line", "model"]
    one, two = first.set_index(keys)["p"], second.set_index(keys)["p"]
    assert len(one) > 0
    pd.testing.assert_series_equal(one.sort_index(), two.sort_index())
