"""Requests for past matches hold only what was known before kick-off."""

import numpy as np
import pandas as pd
import pytest

from backtest import inputs
from backtest.lineup_positions import assign_groups
from fairprice import constants as shipped
from fairprice.price import price_match

pytestmark = pytest.mark.unit


@pytest.fixture(scope="module")
def teams(league_results) -> pd.DataFrame:
    return inputs.team_rows(league_results)


def test_team_history_uses_at_most_twenty_earlier_matches(teams, league_results) -> None:
    last = league_results.iloc[-1]

    history = inputs.team_history(teams, last["home_code"], last["date"])

    assert history["shots"]["matches"] == 20
    assert 0 <= history["shots"]["home_matches"] <= 20
    earlier = teams[(teams["code"] == last["home_code"]) & (teams["date"] < last["date"])]
    assert history["shots"]["made_per_match"] == pytest.approx(
        earlier["shots"].tail(20).mean(), abs=1e-4
    )


def test_team_with_no_earlier_match_has_no_history(teams, league_results) -> None:
    first = league_results.iloc[0]

    assert inputs.team_history(teams, first["home_code"], first["date"]) == {}


def test_league_average_falls_back_to_last_season_early_on(teams, league_results) -> None:
    early = league_results[league_results["season"] == 2027].iloc[2]["date"]
    last_season = teams[teams["season"] == 2026]["shots"].mean()

    averages = inputs.league_averages(teams, 2027, early)

    assert averages["shots"] == pytest.approx(last_season)


def test_league_average_with_nothing_to_go_on_is_refused(teams, league_results) -> None:
    with pytest.raises(ValueError, match="no league averages"):
        inputs.league_averages(teams, 2026, league_results.iloc[0]["date"])


def test_referee_record_counts_only_earlier_matches(league_results) -> None:
    match = league_results.iloc[10]

    record = inputs.referee_record(league_results, match["referee"], match["date"])
    nobody = inputs.referee_record(league_results, "Nobody", match["date"])

    earlier = league_results[
        (league_results["referee"] == match["referee"]) & (league_results["date"] < match["date"])
    ]
    assert record["games"] == len(earlier)
    assert nobody is None


def _entry(league_players, index: int):
    players = assign_groups(league_players)
    row = players[players["minutes"] > 0].iloc[index]
    appearances = players[players["player"] == row.player]
    return row, appearances, inputs.player_entry(row, appearances)


def test_player_history_never_reaches_the_match_day(league_players) -> None:
    row, appearances, entry = _entry(league_players, len(league_players) - 5)

    history = entry["stats"]["shots"]["history"]
    earlier = appearances[appearances["date"] < row.date]

    assert len(history) == min(20, len(earlier))
    assert history[0][1] == earlier.iloc[-1]["shots"]  # newest first


def test_player_with_three_earlier_matches_gets_three(league_players) -> None:
    players = assign_groups(league_players)
    one = players[players["player"] == players.iloc[0]["player"]]
    row = one.iloc[3]

    entry = inputs.player_entry(row, one)

    assert len(entry["stats"]["shots"]["history"]) == 3
    assert entry["starts"] == 3


def test_stat_not_collected_is_left_out_and_card_needs_fouls(league_players) -> None:
    _, _, entry = _entry(league_players, len(league_players) - 5)

    assert "tackles" not in entry["stats"]  # the second season has no tackles
    assert inputs.CARD in entry["stats"]


def test_bench_player_is_priced_for_any_part(league_players) -> None:
    players = assign_groups(league_players)
    row = players[~players["started"]].iloc[-1]

    entry = inputs.player_entry(row, players[players["player"] == row.player])

    assert entry["status"] == "bench"
    assert entry["rules"][inputs.OWN]["shots"] == "any_part"


def test_built_request_prices_without_error(league_results, league_players, teams) -> None:
    players = assign_groups(league_players)
    match = next(league_results.iloc[[-1]].itertuples(index=False))
    squad = players[players["match_id"] == match.match_id]
    appearances = {int(code): rows for code, rows in players.groupby("player")}

    request = inputs.build_request(match, squad, appearances, teams, league_results)
    reply = price_match(request, shipped.load())

    assert len(reply["players"]) == len(squad)
    assert reply["teams"]["home"]["shots"]["used_match_odds"] is True
    assert request["league_cards_per_game"] == pytest.approx(
        2
        * np.mean(
            [
                *league_results[league_results.date < match.date]
                .query("season == 2027")[["home_yellows", "away_yellows"]]
                .to_numpy()
                .ravel()
            ]
        ),
        abs=0.01,
    )
