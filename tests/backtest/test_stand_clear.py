"""The pre-registered test of prices that stand clear of the market.

Written and committed before any price was pulled from the UK Odds API, so the
pass mark cannot move after the results are seen.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from backtest import stand_clear
from fairprice import constants
from fairprice.gate import GateConstants
from fairprice.settlement import Rule, RuleEntry

pytestmark = pytest.mark.unit

CONSTANTS = (
    Path(__file__).parents[2] / "skills/statshub-value-finder/scripts/fairprice/constants.json"
)

PLAIN = GateConstants(0.9, 0.03, 1.0, 3, 0.10)
SAME_RULE = tuple(
    RuleEntry(book, "*", "*", Rule.CARRY_OVER_MUST_START, "test")
    for book in ("Bet365", "Sky Bet", "Paddy Power")
)
MIXED_RULES = (
    RuleEntry("Bet365", "*", "*", Rule.MUST_START, "test"),
    RuleEntry("Sky Bet", "*", "*", Rule.CARRY_OVER_ANY_PART, "test"),
    RuleEntry("Paddy Power", "*", "*", Rule.CARRY_OVER_ANY_PART, "test"),
)


def _prices(books: dict[str, float], match_id: int = 1, player: int = 7, line: float = 1.5):
    return pd.DataFrame(
        [
            {
                "match_id": match_id,
                "player": player,
                "stat": "shots",
                "line": line,
                "book": b,
                "price": p,
            }
            for b, p in books.items()
        ]
    )


def _chances(own: float = 0.45, carry: float = 0.45, hit: int = 1, started: bool = True, line=1.5):
    return pd.DataFrame(
        [
            {
                "match_id": 1,
                "player": 7,
                "stat": "shots",
                "kind": kind,
                "line": line,
                "p": p,
                "hit": hit,
                "started": started,
            }
            for kind, p in (("own", own), ("carry", carry))
        ]
    )


def test_the_judged_book_is_left_out_of_its_own_reference() -> None:
    prices = _prices({"Bet365": 2.4, "Betfred": 2.0, "Coral": 1.9, "Unibet": 1.8})

    judged = stand_clear.judge(prices, _chances(), SAME_RULE, PLAIN)

    row = judged.iloc[0]
    assert row["book"] == "Bet365" and row["status"] == stand_clear.JUDGED
    assert row["market"] == 0.5 and row["other_books"] == 3
    assert row["edge"] == pytest.approx(2.4 * (0.9 * 0.5 + 0.1 * 0.45) - 1, abs=1e-4)
    assert bool(row["passes"]) is True


def test_only_the_owner_s_three_books_are_judged() -> None:
    prices = _prices({"Bet365": 2.0, "Sky Bet": 1.9, "Betfred": 2.6, "Coral": 1.9, "Unibet": 1.8})

    judged = stand_clear.judge(prices, _chances(), SAME_RULE, PLAIN)

    assert sorted(judged["book"]) == ["Bet365", "Sky Bet"]


def test_an_owner_book_under_another_rule_is_converted_before_it_is_a_reference() -> None:
    # Sky Bet 2.5 under carry (0.4) judged for Bet365 under own (0.5): 0.4 x 0.5 / 0.4 = 0.5
    prices = _prices({"Bet365": 2.2, "Sky Bet": 2.5, "Coral": 1.6, "Unibet": 1.6})

    judged = stand_clear.judge(prices, _chances(own=0.5, carry=0.4), MIXED_RULES, PLAIN)

    bet365 = judged.set_index("book").loc["Bet365"]
    assert bet365["kind"] == "own" and bet365["model"] == 0.5
    assert bet365["market"] == pytest.approx(0.5)


def test_bets_are_settled_on_the_count_each_book_s_rule_uses() -> None:
    chances = _chances().assign(hit=lambda t: np.where(t["kind"] == "own", 0, 1))
    prices = _prices({"Bet365": 2.0, "Sky Bet": 2.0, "Coral": 2.0, "Unibet": 2.0})

    judged = stand_clear.judge(prices, chances, MIXED_RULES, PLAIN).set_index("book")

    assert judged.loc["Bet365", "hit"] == 0 and judged.loc["Sky Bet", "hit"] == 1


def test_players_who_did_not_start_are_left_out() -> None:
    prices = _prices({"Bet365": 2.4, "Betfred": 2.0, "Coral": 1.9, "Unibet": 1.8})

    assert stand_clear.judge(prices, _chances(started=False), SAME_RULE, PLAIN).empty


def test_a_line_the_fair_price_does_not_cover_is_counted_not_judged() -> None:
    prices = _prices({"Bet365": 2.4, "Betfred": 2.0, "Coral": 1.9, "Unibet": 1.8}, line=4.5)

    judged = stand_clear.judge(prices, _chances(), SAME_RULE, PLAIN)

    assert judged.iloc[0]["status"] == stand_clear.NO_LINE and not judged.iloc[0]["passes"]


def test_too_few_other_books_is_counted_not_judged() -> None:
    prices = _prices({"Bet365": 2.4, "Betfred": 2.0})

    judged = stand_clear.judge(prices, _chances(), SAME_RULE, PLAIN)

    assert judged.iloc[0]["status"] == stand_clear.TOO_FEW_BOOKS and not judged.iloc[0]["passes"]


@pytest.mark.parametrize(
    ("columns", "message"),
    [(["match_id", "player", "stat", "line", "book"], "missing"), (None, "more than once")],
)
def test_malformed_prices_are_refused(columns, message) -> None:
    prices = _prices({"Bet365": 2.4, "Coral": 2.0})
    prices = pd.concat([prices, prices]) if columns is None else prices[columns]

    with pytest.raises(ValueError, match=message):
        stand_clear.judge(prices, _chances(), SAME_RULE, PLAIN)


def test_a_price_that_is_not_a_price_is_refused() -> None:
    prices = _prices({"Bet365": 0.9, "Coral": 2.0})

    with pytest.raises(ValueError, match="above 1"):
        stand_clear.judge(prices, _chances(), SAME_RULE, PLAIN)


def test_one_bet_per_line_goes_to_the_owner_s_best_price() -> None:
    prices = _prices(
        {"Bet365": 2.1, "Sky Bet": 2.3, "Paddy Power": 2.3, "Coral": 1.9, "Unibet": 1.9}
    )
    judged = stand_clear.judge(prices, _chances(), SAME_RULE, PLAIN)

    bets = stand_clear.one_per_line(judged)

    assert bets["book"].tolist() == ["Paddy Power"]


def _bets(
    n: int, final: float, true_chance: float, price: float, matches: int = 200, seed: int = 3
):
    rng = np.random.default_rng(seed)
    return pd.DataFrame(
        {
            "match_id": np.arange(n) % matches,
            "price": price,
            "final": final,
            "hit": (rng.uniform(size=n) < true_chance).astype(int),
            "passes": True,
        }
    )


def test_a_real_edge_on_enough_bets_is_value_shown() -> None:
    found = stand_clear.verdict_of(_bets(4000, final=0.52, true_chance=0.56, price=2.0))

    assert found["label"] == stand_clear.VALUE_SHOWN
    assert found["return_low"] > 0


def test_no_edge_is_never_value_shown() -> None:
    found = stand_clear.verdict_of(_bets(4000, final=0.50, true_chance=0.50, price=1.94))

    assert found["label"] in (stand_clear.CONSISTENT, stand_clear.NOT_VALUE)


def test_bets_landing_well_short_of_their_final_chance_are_not_value() -> None:
    found = stand_clear.verdict_of(_bets(2000, final=0.55, true_chance=0.45, price=1.95))

    assert found["label"] == stand_clear.NOT_VALUE


def test_a_clear_loss_is_not_value_even_when_the_chances_were_right() -> None:
    found = stand_clear.verdict_of(_bets(4000, final=0.40, true_chance=0.40, price=2.2))

    assert found["label"] == stand_clear.NOT_VALUE and found["return_high"] < 0


def test_fewer_than_a_hundred_bets_is_too_few_to_judge() -> None:
    found = stand_clear.verdict_of(_bets(99, final=0.52, true_chance=0.9, price=2.0))

    assert found["label"] == stand_clear.TOO_FEW_BETS and found["n"] == 99


def test_only_bets_the_gate_passed_are_counted() -> None:
    bets = _bets(300, final=0.5, true_chance=0.5, price=2.0).assign(passes=lambda t: t.index < 150)

    assert stand_clear.verdict_of(bets)["n"] == 150


def test_the_whole_test_runs_from_prices_to_one_verdict() -> None:
    prices = _prices({"Bet365": 2.4, "Betfred": 2.0, "Coral": 1.9, "Unibet": 1.8})

    found = stand_clear.run(prices, _chances(), SAME_RULE)

    assert found["label"] == stand_clear.TOO_FEW_BETS
    assert found["lines"] == 1 and found["n"] == 1
    assert found["gate"]["anchor_power"] == 1.07 and found["gate"]["market_weight"] == 0.9


def test_the_pinned_gate_is_the_one_the_skill_ships() -> None:
    raw = json.loads(CONSTANTS.read_text(encoding="utf-8"))

    assert constants.parse(raw).gate == stand_clear.PREREGISTERED_GATE


def test_only_the_shipped_model_s_chances_are_used() -> None:
    other = _chances(own=0.9, carry=0.9).assign(model="new_no_factor")
    chances = pd.concat([_chances().assign(model="new"), other])
    prices = _prices({"Bet365": 2.4, "Betfred": 2.0, "Coral": 1.9, "Unibet": 1.8})

    judged = stand_clear.judge(prices, chances, SAME_RULE, PLAIN)

    assert judged.iloc[0]["model"] == 0.45


def test_two_fair_chances_for_one_line_are_refused() -> None:
    chances = pd.concat([_chances(), _chances(own=0.3)])
    prices = _prices({"Bet365": 2.4, "Coral": 2.0})

    with pytest.raises(ValueError, match="more than once"):
        stand_clear.judge(prices, chances, SAME_RULE, PLAIN)


def test_a_started_flag_that_is_not_true_or_false_is_refused() -> None:
    chances = _chances().assign(started="False")
    prices = _prices({"Bet365": 2.4, "Coral": 2.0})

    with pytest.raises(ValueError, match="true or false"):
        stand_clear.judge(prices, chances, SAME_RULE, PLAIN)


def test_a_price_row_with_no_player_is_refused() -> None:
    prices = _prices({"Bet365": 2.4, "Coral": 2.0}).assign(player=None)

    with pytest.raises(ValueError, match="empty match, player"):
        stand_clear.judge(prices, _chances(), SAME_RULE, PLAIN)


def test_the_same_line_written_as_text_and_number_is_still_a_duplicate() -> None:
    prices = _prices({"Bet365": 2.4}).astype({"line": object})
    prices = pd.concat([prices, prices.assign(line="1.5")])

    with pytest.raises(ValueError, match="more than once"):
        stand_clear.judge(prices, _chances(), SAME_RULE, PLAIN)


def test_the_best_price_is_chosen_before_asking_whether_it_can_be_judged() -> None:
    judged = pd.DataFrame(
        {
            "match_id": [1, 1],
            "player": [7, 7],
            "stat": ["shots", "shots"],
            "line": [1.5, 1.5],
            "book": ["Bet365", "Sky Bet"],
            "price": [2.6, 2.2],
            "status": [stand_clear.NO_LINE, stand_clear.JUDGED],
        }
    )

    assert stand_clear.one_per_line(judged).empty


def test_bets_from_too_few_matches_are_too_few_to_judge() -> None:
    found = stand_clear.verdict_of(_bets(500, final=0.5, true_chance=0.9, price=2.0, matches=9))

    assert found["label"] == stand_clear.TOO_FEW_BETS and found["matches"] == 9


def test_no_passed_bets_still_gives_every_field() -> None:
    found = stand_clear.verdict_of(_bets(50, 0.5, 0.5, 2.0).assign(passes=False))

    assert set(found) == set(stand_clear.VERDICT_KEYS) and found["landed"] is None


def test_a_price_well_clear_of_the_next_best_carries_the_check_flag() -> None:
    prices = _prices({"Bet365": 2.4, "Betfred": 2.0, "Coral": 1.9, "Unibet": 1.8})

    judged = stand_clear.judge(prices, _chances(), SAME_RULE, PLAIN)

    assert bool(judged.iloc[0]["check"]) is True
