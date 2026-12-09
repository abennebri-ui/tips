"""Turning a vendor snapshot into the stand-clear test's price rows."""

from __future__ import annotations

import pandas as pd
import pytest

from backtest.ukodds import link

pytestmark = pytest.mark.unit


def _sel(name, line, odds, book, kind="sportsbook"):
    return {
        "selection_name": name,
        "line": line,
        "odds": odds,
        "bookmaker_name": book,
        "bookmaker_type": kind,
        "status": "ACTIVE",
    }


def _doc(*markets, title="Everton v Fulham", captured="2026-12-06T13:19:47.7Z"):
    return {
        "resolved_captured_at": captured,
        "snapshot": {
            "event_id": "evt_1",
            "event_title": title,
            "kickoff_utc": "2026-12-06T14:00:00Z",
            "markets": [{"market_name": name, "selections": sels} for name, sels in markets],
        },
    }


def test_player_overs_become_one_row_per_book_with_the_owner_s_names() -> None:
    doc = _doc(
        (
            "Player Shots",
            [
                _sel("Thierno Barry Over 1.5", "1.5", 2.1, "SkyBet"),
                _sel("Thierno Barry Over 1.5", "1.5", 2.0, "PaddyPower"),
                _sel("Thierno Barry Under 1.5", "1.5", 1.7, "Bet365"),
            ],
        ),
        ("Total Corners", [_sel("Over 9.5", "9.5", 1.9, "Bet365")]),
    )

    rows = link.snapshot_prices(doc)

    assert rows[["name", "stat", "line", "book", "price"]].values.tolist() == [
        ["Thierno Barry", "shots", 1.5, "Sky Bet", 2.1],
        ["Thierno Barry", "shots", 1.5, "Paddy Power", 2.0],
    ]
    assert rows["home"].iloc[0] == "Everton" and rows["away"].iloc[0] == "Fulham"
    assert str(rows["captured"].iloc[0]).startswith("2026-12-06 13:19:47")


def test_a_card_price_is_the_half_line() -> None:
    doc = _doc(("To Be Shown A Card", [_sel("Harrison Reed", None, 3.75, "SkyBet")]))

    rows = link.snapshot_prices(doc)

    assert rows[["name", "stat", "line"]].values.tolist() == [["Harrison Reed", "card", 0.5]]


def test_exchange_prices_are_left_out() -> None:
    doc = _doc(
        (
            "Player Fouls",
            [
                _sel("Kenny Tete Over 0.5", "0.5", 1.3, "Betfair", "exchange"),
                _sel("Kenny Tete Over 0.5", "0.5", 1.2, "Coral"),
            ],
        )
    )

    assert link.snapshot_prices(doc)["book"].tolist() == ["Coral"]


def test_unusable_prices_and_names_that_disagree_with_the_line_are_dropped() -> None:
    doc = _doc(
        (
            "Player Shots",
            [
                _sel("A Player Over 1.5", "2.5", 2.0, "Coral"),
                _sel("B Player Over 1.5", "1.5", 1.0, "Coral"),
                _sel("C Player Over 1.5", "1.5", None, "Coral"),
                _sel("D Player Over 1.5", "1.5", 2.2, "Coral"),
            ],
        )
    )

    assert link.snapshot_prices(doc)["name"].tolist() == ["D Player"]


def test_one_book_quoting_one_line_twice_keeps_the_better_price() -> None:
    doc = _doc(
        (
            "Player Shots",
            [
                _sel("D Player Over 1.5", "1.5", 2.2, "Coral"),
                _sel("D Player Over 1.5", "1.5", 2.4, "Coral"),
            ],
        )
    )

    assert link.snapshot_prices(doc)["price"].tolist() == [2.4]


def test_a_vendor_team_name_maps_to_its_fpl_code() -> None:
    assert link.team_code("Man Utd") == 1 and link.team_code("Brighton") == 36

    with pytest.raises(ValueError, match="no team code"):
        link.team_code("Real Madrid")


def _fpl():
    matches = pd.DataFrame(
        {"match_id": ["m1"], "home_code": [11], "away_code": [54], "season": [2027]}
    )
    played = pd.DataFrame(
        {"match_id": ["m1", "m1", "m2"], "player": [101, 102, 103], "started": [True, False, True]}
    )
    roster = pd.DataFrame(
        {
            "player": [101, 102, 103],
            "full": ["thierno barry", "kenny tete", "harrison reed"],
            "web": ["barry", "tete", "reed"],
        }
    )
    return matches, played, roster


def test_rows_are_linked_to_the_fpl_match_and_player() -> None:
    rows = link.snapshot_prices(
        _doc(
            (
                "Player Shots",
                [
                    _sel("Thierno Barry Over 1.5", "1.5", 2.1, "SkyBet"),
                    _sel("Harrison Reed Over 0.5", "0.5", 1.5, "SkyBet"),
                    _sel("Nobody Known Over 0.5", "0.5", 1.5, "SkyBet"),
                ],
            )
        )
    )

    linked, unmatched = link.link(rows, *_fpl())

    assert linked[["match_id", "player", "name"]].values.tolist() == [["m1", 101, "Thierno Barry"]]
    assert sorted(unmatched) == ["Harrison Reed", "Nobody Known"]


def test_a_snapshot_for_a_match_not_in_the_outcomes_is_refused() -> None:
    rows = link.snapshot_prices(
        _doc(
            ("Player Shots", [_sel("Thierno Barry Over 1.5", "1.5", 2.1, "SkyBet")]),
            title="Arsenal v Chelsea",
        )
    )

    with pytest.raises(ValueError, match="no played match"):
        link.link(rows, *_fpl())
