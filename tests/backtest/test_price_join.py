"""Pulled prices are tied to the right match, player, count and result."""

from __future__ import annotations

import pandas as pd
import pytest

from backtest.prices import join
from fairprice.settlement import Rule, RuleEntry

RULES = (
    RuleEntry("Bet365", "premier_league", "*", Rule.CARRY_OVER_MUST_START),
    RuleEntry("Sky Bet", "premier_league", "*", Rule.CARRY_OVER_ANY_PART),
    RuleEntry("Paddy Power", "premier_league", "*", Rule.CARRY_OVER_ANY_PART),
)
MATCH = "chelsea-v-liverpool.0ve1isv"


def _names() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "player": [1, 2, 3, 4],
            "first_name": ["Moisés", "Pedro", "João Pedro", "Wesley"],
            "second_name": ["Caicedo Corozo", "Lomba Neto", "Junqueira de Jesus", "Fofana"],
            "web_name": ["Caicedo", "Neto", "João Pedro", "Fofana"],
        }
    )


def _matches() -> pd.DataFrame:
    return pd.DataFrame({"season": [2027], "match_id": ["m1"], "home_code": [8], "away_code": [14]})


def _lines() -> pd.DataFrame:
    """Caicedo started, Neto came on; Fofana was not in the match."""
    rows = []
    for player, started, kinds in ((1, True, ("own", "carry")), (2, False, ("own",))):
        for kind in kinds:
            rows.append(
                {
                    "match_id": "m1",
                    "player": player,
                    "side": "home",
                    "started": started,
                    "date": pd.Timestamp("2026-12-05"),
                    "stat": "shots",
                    "kind": kind,
                    "line": 0.5,
                    "p": 0.6 if kind == "carry" else 0.5,
                    "hit": 1,
                }
            )
    return pd.DataFrame(rows)


def _prices(player: str, line: float = 0.5, **books: float) -> pd.DataFrame:
    row = {
        "match": MATCH,
        "team": "Chelsea",
        "stat": "shots",
        "line": line,
        "player": player,
        "bet365": None,
        "sky_bet": None,
        "paddy_power": None,
        "other": 2.0,
        "other_book": "Betano",
    }
    return pd.DataFrame([{**row, **books}])


def _bets(prices: pd.DataFrame) -> pd.DataFrame:
    return join.to_bets(prices, _lines(), _names(), _matches(), RULES, 2027)


def test_normalise_strips_accents_case_and_punctuation() -> None:
    assert join.normalise("Pep Chavarría") == "pep chavarria"
    assert join.normalise("Mahdi Nicoll-Jazuli") == "mahdi nicoll jazuli"


def test_match_teams_reads_both_codes_from_the_match_id() -> None:
    assert join.match_teams("brighton-hove-albion-v-newcastle-united.1y35i8v") == (36, 4)


def test_match_teams_rejects_text_that_is_not_a_match_id() -> None:
    with pytest.raises(ValueError, match="not a StatsHub match id"):
        join.match_teams("chelsea")


def test_team_code_fails_loudly_for_an_unknown_team() -> None:
    with pytest.raises(ValueError, match="no team code"):
        join.team_code("Real Madrid")


@pytest.mark.parametrize(
    ("name", "code"),
    [("Moisés Caicedo", 1), ("Pedro Neto", 2), ("João Pedro", 3), ("Fofana", 4), ("Nobody", None)],
)
def test_find_player_matches_full_short_and_partial_names(name: str, code: int | None) -> None:
    assert join.find_player(name, join.roster_names(_names())) == code


def test_find_player_refuses_a_name_two_players_share() -> None:
    names = pd.DataFrame(
        {
            "player": [1, 2],
            "first_name": ["Jacob", "Matty"],
            "second_name": ["Murphy", "Murphy"],
            "web_name": ["J.Murphy", "M.Murphy"],
        }
    )

    assert join.find_player("Murphy", join.roster_names(names)) is None


@pytest.mark.parametrize(
    ("rule", "started", "kind"),
    [
        (Rule.CARRY_OVER_MUST_START, True, "carry"),
        (Rule.CARRY_OVER_MUST_START, False, None),
        (Rule.CARRY_OVER_ANY_PART, False, "own"),
        (Rule.MUST_START, True, "own"),
        (Rule.ANY_PART, False, "own"),
    ],
)
def test_bet_kind_follows_the_settlement_rule(rule: Rule, started: bool, kind: str | None) -> None:
    assert join.bet_kind(rule, started) == kind


def test_a_starter_is_judged_on_the_count_with_his_replacement() -> None:
    bets = _bets(_prices("Moisés Caicedo", bet365=1.67, sky_bet=1.6))

    assert bets["status"].tolist() == [join.BET, join.BET]
    assert bets["kind"].tolist() == ["carry", "carry"]
    assert bets["p"].tolist() == [0.6, 0.6]
    assert bets["book"].tolist() == ["Bet365", "Sky Bet"]
    assert bets["best"].tolist() == [2.0, 2.0]


def test_a_substitute_is_void_at_a_must_start_book_and_live_elsewhere() -> None:
    bets = _bets(_prices("Pedro Neto", bet365=1.53, paddy_power=1.44))

    by_book = bets.set_index("book")
    assert by_book.loc["Bet365", "status"] == join.NOT_STARTED
    assert by_book.loc["Paddy Power", "status"] == join.BET
    assert by_book.loc["Paddy Power", "kind"] == "own"
    assert by_book.loc["Paddy Power", "p"] == 0.5


def test_a_player_who_did_not_play_is_void_and_an_unknown_name_is_reported() -> None:
    prices = pd.concat([_prices("Wesley Fofana", bet365=2.2), _prices("Not A Player", bet365=3.0)])

    bets = _bets(prices).set_index("name")

    assert bets.loc["Wesley Fofana", "status"] == join.NOT_PLAYED
    assert bets.loc["Not A Player", "status"] == join.NO_NAME


def test_a_line_the_model_did_not_price_is_marked() -> None:
    bets = _bets(_prices("Moisés Caicedo", line=5.5, bet365=9.0))

    assert bets["status"].tolist() == [join.NO_LINE]


def test_a_match_that_was_never_played_is_an_error() -> None:
    prices = _prices("Moisés Caicedo", bet365=1.67).assign(match="arsenal-v-fulham.abc")

    with pytest.raises(ValueError, match="no played match"):
        _bets(prices.assign(team="Arsenal"))
