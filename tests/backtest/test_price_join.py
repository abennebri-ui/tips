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


@pytest.mark.parametrize(
    ("raw", "plain"),
    [
        ("Ødegaard", "odegaard"),
        ("Christian Nørgaard", "christian norgaard"),
        ("Pascal Groß", "pascal gross"),
        ("F.Kadıoğlu", "f kadioglu"),
        ("O'Shea", "oshea"),
        ("Dara OShea", "dara oshea"),
        ("Luke O’Nien", "luke onien"),
    ],
)
def test_normalise_spells_letters_and_apostrophes_the_way_other_feeds_do(raw, plain) -> None:
    assert join.normalise(raw) == plain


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


def _shared_surname() -> pd.DataFrame:
    return join.roster_names(
        pd.DataFrame(
            {
                "player": [1],
                "first_name": ["João"],
                "second_name": ["Gomes"],
                "web_name": ["J.Gomes"],
            }
        )
    )


def test_find_player_does_not_credit_a_team_mate_who_shares_the_surname() -> None:
    assert join.find_player("André Gomes", _shared_surname()) is None


def test_find_player_accepts_a_surname_when_the_first_names_agree() -> None:
    assert join.find_player("Joao V. Gomes", _shared_surname()) == 1
    assert join.find_player("Gomes", _shared_surname()) == 1


def test_find_player_never_matches_a_roster_row_with_no_name() -> None:
    blank = pd.DataFrame({"player": [5], "full": [""], "web": [""]})

    assert join.find_player("Pedro Neto", blank) is None


def test_a_team_that_is_not_in_the_fixture_is_an_error() -> None:
    with pytest.raises(ValueError, match="not one of the two teams"):
        _bets(_prices("Moisés Caicedo", bet365=1.67).assign(team="Arsenal"))


def test_two_spellings_of_one_player_are_refused_rather_than_counted_twice() -> None:
    prices = pd.concat([_prices("Moisés Caicedo", bet365=1.67), _prices("M. Caicedo", bet365=1.67)])

    with pytest.raises(ValueError, match="more than once"):
        _bets(prices)


def test_lines_from_more_than_one_model_are_refused() -> None:
    doubled = pd.concat([_lines(), _lines()])

    with pytest.raises(ValueError, match="one row per"):
        join.to_bets(
            _prices("Moisés Caicedo", bet365=1.67), doubled, _names(), _matches(), RULES, 2027
        )


def test_a_player_who_played_but_has_no_fair_price_is_not_called_absent() -> None:
    # Fofana kept goal: he appeared, and the walk-forward has no line for him
    appeared = pd.DataFrame(
        {
            "match_id": "m1",
            "player": [1, 2, 4],
            "side": "home",
            "started": [True, False, True],
        }
    )

    bets = join.to_bets(
        _prices("Wesley Fofana", paddy_power=3.0),
        _lines(),
        _names(),
        _matches(),
        RULES,
        2027,
        appeared,
    )

    assert bets["status"].tolist() == [join.NO_LINE]


def test_a_row_without_the_best_price_anywhere_is_refused() -> None:
    prices = _prices("Moisés Caicedo", bet365=1.67).assign(other=float("nan"))

    with pytest.raises(ValueError, match="best price anywhere is missing"):
        _bets(prices)


def test_best_price_is_never_below_one_of_the_three_bookmakers() -> None:
    bets = _bets(_prices("Moisés Caicedo", bet365=2.4, sky_bet=1.6))

    assert bets["best"].tolist() == [2.4, 2.4]


def test_bets_say_whether_the_player_started() -> None:
    prices = pd.concat([_prices("Moisés Caicedo", sky_bet=1.6), _prices("Pedro Neto", sky_bet=1.5)])

    bets = _bets(prices).set_index("name")

    assert bool(bets.loc["Moisés Caicedo", "started"]) is True
    assert bool(bets.loc["Pedro Neto", "started"]) is False


@pytest.mark.parametrize(
    ("name", "code"),
    [
        ("Jack Fletcher", None),
        ("Tyler Fletcher", 6),
        ("T Fletcher", 6),
        ("Fletcher", 6),
        ("Morgan Gibbs-White", None),
        ("Ben White", 5),
    ],
)
def test_a_short_name_never_matches_a_different_first_name(name: str, code: int | None) -> None:
    names = pd.DataFrame(
        {
            "player": [5, 6],
            "first_name": ["Benjamin", "Tyler"],
            "second_name": ["White", "Fletcher"],
            "web_name": ["White", "Fletcher"],
        }
    )

    assert join.find_player(name, join.roster_names(names)) == code
