"""Loaders for the two public sources, on small files written for the test."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from backtest.data import football_data, fpl

pytestmark = pytest.mark.unit

MATCH = "25-26-prem-arsenal-vs-chelsea"


def _write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(path, index=False)


def _stats(player_id, minutes, shots, start=0, finish=90, tackles=1):
    return {
        "player_id": player_id,
        "match_id": MATCH,
        "minutes_played": minutes,
        "total_shots": shots,
        "shots_on_target": "",
        "tackles": tackles,
        "fouls_committed": 1,
        "was_fouled": "",
        "start_min": start,
        "finish_min": finish,
    }


@pytest.fixture
def root(tmp_path: Path) -> Path:
    week = tmp_path / "2025-2026" / "By Tournament" / "Premier League" / "GW1"
    _write(
        week / "matches.csv",
        [
            {
                "gameweek": 1,
                "kickoff_time": "2025-08-16T16:30:00+00:00",
                "home_team": 3.0,
                "away_team": 8.0,
                "finished": True,
                "match_id": MATCH,
            },
            {
                "gameweek": 2,
                "kickoff_time": "2025-08-23T14:00:00+00:00",
                "home_team": 8.0,
                "away_team": 3.0,
                "finished": False,
                "match_id": "later",
            },
        ],
    )
    _write(
        week / "playermatchstats.csv",
        [_stats(1, 90, 3), _stats(2, 25, "", 0, 90), _stats(3, 0, "", "", "")],
    )
    _write(
        week / "lineups.csv",
        [
            {
                "match_id": MATCH,
                "team_side": "home",
                "player_id": 9,
                "is_starting": True,
                "formation": "4-3-3",
            },
            {
                "match_id": MATCH,
                "team_side": "home",
                "player_id": 1,
                "is_starting": True,
                "formation": "4-3-3",
            },
            {
                "match_id": MATCH,
                "team_side": "away",
                "player_id": 2,
                "is_starting": False,
                "formation": "4-4-2",
            },
            {
                "match_id": MATCH,
                "team_side": "away",
                "player_id": 3,
                "is_starting": False,
                "formation": "4-4-2",
            },
        ],
    )
    _write(
        week / "player_gameweek_stats.csv",
        [
            {"id": 1, "gw": 1, "yellow_cards": 1, "red_cards": 0},
            {"id": 2, "gw": 1, "yellow_cards": 0, "red_cards": 0},
        ],
    )
    _write(
        tmp_path / "2025-2026" / "players.csv",
        [
            {
                "player_code": 101,
                "player_id": 1,
                "web_name": "One",
                "team_code": 3,
                "position": "Forward",
            },
            {
                "player_code": 102,
                "player_id": 2,
                "web_name": "Two",
                "team_code": 8,
                "position": "Defender",
            },
            {
                "player_code": 103,
                "player_id": 3,
                "web_name": "Three",
                "team_code": 8,
                "position": "Midfielder",
            },
        ],
    )
    return tmp_path


def test_unfinished_matches_are_left_out(root: Path) -> None:
    matches = fpl.load_matches(root, 2026)

    assert list(matches["match_id"]) == [MATCH]
    assert matches.iloc[0]["date"] == pd.Timestamp("2025-08-16")
    assert (matches.iloc[0]["home_code"], matches.iloc[0]["away_code"]) == (3, 8)


def test_player_rows_use_the_lineup_for_starters_sides_and_slots(root: Path) -> None:
    players = fpl.load_player_matches(root, 2026).set_index("player")

    assert players.loc[101, "started"] and players.loc[101, "side"] == "home"
    assert players.loc[101, "slot"] == 1 and players.loc[101, "formation"] == "4-3-3"
    assert not players.loc[102, "started"]  # start_min says 0 but the lineup says bench
    assert players.loc[102, "side"] == "away" and players.loc[102, "coarse"] == "D"


def test_blank_counts_are_zero_but_an_uncollected_stat_stays_missing(root: Path) -> None:
    players = fpl.load_player_matches(root, 2026).set_index("player")

    assert players.loc[102, "shots"] == 0.0
    assert players["sot"].isna().all() and players["fouls_won"].isna().all()
    assert players.loc[101, "carded"] == 1.0 and players.loc[102, "carded"] == 0.0
    assert players.loc[103, "minutes"] == 0.0


def test_without_a_lineup_file_starters_come_from_entry_minutes(tmp_path: Path) -> None:
    folder = tmp_path / "2024-2025"
    _write(
        folder / "matches" / "matches.csv",
        [
            {
                "gameweek": 3,
                "kickoff_time": "2024-09-01 14:00",
                "home_team": 3,
                "away_team": 8,
                "finished": True,
                "match_id": MATCH,
            }
        ],
    )
    _write(
        folder / "playermatchstats" / "playermatchstats.csv",
        [_stats(1, 90, 2), _stats(2, 20, 1, 70, 90)],
    )
    _write(
        folder / "players" / "players.csv",
        [
            {
                "player_code": 101,
                "player_id": 1,
                "web_name": "One",
                "team_code": 3,
                "position": "Forward",
            },
            {
                "player_code": 102,
                "player_id": 2,
                "web_name": "Two",
                "team_code": 20,
                "position": "Defender",
            },
        ],
    )

    players = fpl.load_player_matches(tmp_path, 2025).set_index("player")

    assert players.loc[101, "started"] and not players.loc[102, "started"]
    assert players.loc[101, "side"] == "home"
    assert players.loc[102, "side"] is None or pd.isna(players.loc[102, "side"])
    assert np.isnan(players.loc[101, "carded"])


def test_missing_files_and_unknown_seasons_are_reported(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="no matches file"):
        fpl.load_matches(tmp_path, 2026)
    with pytest.raises(ValueError, match="season must be one of"):
        fpl.load_matches(tmp_path, 1999)


def _result(home="Arsenal", away="Man United"):
    row = {
        "Div": "E0",
        "Date": "16/08/2025",
        "HomeTeam": home,
        "AwayTeam": away,
        "Referee": " A Taylor ",
    }
    row.update({"B365H": 1.5, "B365D": 4.2, "B365A": 6.0, "B365>2.5": 1.7, "B365<2.5": 2.1})
    row.update(
        {
            "HS": 14,
            "AS": 9,
            "HST": 5,
            "AST": 3,
            "HC": 6,
            "AC": 4,
            "HF": 10,
            "AF": 12,
            "HY": 1,
            "AY": 3,
            "HR": 0,
            "AR": 1,
        }
    )
    return row


def test_results_carry_codes_odds_counts_and_a_trimmed_referee(tmp_path: Path) -> None:
    _write(tmp_path / "E0_2526.csv", [_result()])

    row = football_data.load_results(tmp_path, 2026).iloc[0]

    assert (row["home_code"], row["away_code"]) == (3, 1)
    assert row["date"] == pd.Timestamp("2025-08-16") and row["referee"] == "A Taylor"
    assert row["odds_over25"] == 1.7 and row["away_reds"] == 1 and row["home_shots"] == 14


def test_an_unknown_team_name_stops_the_load(tmp_path: Path) -> None:
    _write(tmp_path / "E0_2526.csv", [_result(home="Wrexham")])

    with pytest.raises(ValueError, match="Wrexham"):
        football_data.load_results(tmp_path, 2026)


def test_a_missing_results_file_is_reported(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        football_data.load_results(tmp_path, 2026)
    with pytest.raises(ValueError):
        football_data.load_results(tmp_path, 1999)


def test_names_come_back_by_player_code_even_without_full_names(root: Path) -> None:
    names = fpl.load_names(root, 2026)

    assert names["player"].tolist() == [101, 102, 103]
    assert names["web_name"].tolist() == ["One", "Two", "Three"]
    assert names["first_name"].tolist() == ["", "", ""]


def test_names_of_a_season_with_no_files_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="no players file"):
        fpl.load_names(tmp_path, 2026)
