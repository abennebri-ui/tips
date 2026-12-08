"""One test decides a bet: the blended chance against the price on offer."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from fairprice import cli
from fairprice import constants as shipped
from fairprice import gate
from fairprice.gate import GateConstants, Reference

pytestmark = pytest.mark.unit

FIXTURE = Path(__file__).parent / "fixtures" / "example_batch.json"
PLAIN = GateConstants(
    market_weight=0.9, threshold=0.03, anchor_power=1.0, min_other_books=3, verify_gap=0.10
)
MUST, ANY = "carry_over_must_start", "carry_over_any_part"


def _priced(must: float = 0.5, any_part: float = 0.4) -> dict:
    """One stat as the command prices it: a chance per rule and a rule per bookmaker."""
    return {
        "prices": {MUST: {"1.5": {"p_over": must}}, ANY: {"1.5": {"p_over": any_part}}},
        "by_bookmaker": {
            "Bet365": {"rule": MUST},
            "Sky Bet": {"rule": ANY},
            "Paddy Power": {"rule": ANY},
        },
    }


def test_a_power_of_one_reads_the_price_as_it_stands() -> None:
    assert gate.one_sided_chance(2.0, 1.0) == 0.5


def test_a_power_above_one_takes_margin_off() -> None:
    assert gate.one_sided_chance(2.0, 1.07) < 0.5


def test_a_price_well_clear_of_the_other_books_passes() -> None:
    found = gate.verdict(2.4, 0.45, Reference(0.5, 3, next_best=2.0), PLAIN)

    assert found["final_chance"] == pytest.approx(0.495)
    assert found["edge"] == pytest.approx(0.188)
    assert found["passes"] is True


def test_bet_at_or_better_is_the_lowest_price_that_clears_the_threshold() -> None:
    found = gate.verdict(2.4, 0.45, Reference(0.5, 3, next_best=2.0), PLAIN)

    lowest = found["bet_at_or_better"]
    assert lowest == 2.09
    assert lowest * 0.495 - 1 >= 0.03 > (lowest - 0.01) * 0.495 - 1


def test_a_model_edge_alone_does_not_pass_at_the_market_price() -> None:
    found = gate.verdict(2.0, 0.60, Reference(0.5, 3, next_best=2.0), PLAIN)

    assert found["edge"] == pytest.approx(0.02)
    assert found["passes"] is False


def test_a_price_far_above_the_next_best_carries_a_check_not_a_bar() -> None:
    found = gate.verdict(2.4, 0.45, Reference(0.5, 3, next_best=2.0), PLAIN)

    assert found["passes"] is True
    assert "20% above the next best price" in found["check"]


def test_a_price_close_to_the_next_best_has_no_check() -> None:
    found = gate.verdict(2.1, 0.45, Reference(0.5, 3, next_best=2.0), PLAIN)

    assert "check" not in found and found["next_best_elsewhere"] == 2.0


def test_too_few_other_bookmakers_means_no_market_chance_and_no_bet() -> None:
    market = {"1.5": {"Bet365": 2.6, "others": [2.0, 1.9]}}

    found = gate.judge_player_stat(market, _priced(), "starter", PLAIN, "x")["1.5"]["over"]

    assert found["Bet365"]["passes"] is False
    assert "2 other bookmakers" in found["Bet365"]["reason"]
    assert "edge" not in found["Bet365"]


def test_the_reference_is_the_best_price_at_the_other_bookmakers() -> None:
    market = {"1.5": {"Bet365": 2.4, "others": [2.0, 1.9, 1.8]}}

    found = gate.judge_player_stat(market, _priced(), "starter", PLAIN, "x")["1.5"]["over"]

    assert found["Bet365"]["market_chance"] == 0.5
    assert found["Bet365"]["other_books"] == 3
    assert found["Bet365"]["next_best_elsewhere"] == 2.0


def test_the_measured_power_lowers_the_market_chance() -> None:
    market = {"1.5": {"Bet365": 2.4, "others": [2.0, 1.9, 1.8]}}
    measured = GateConstants(0.9, 0.03, 1.07, 3, 0.10)

    found = gate.judge_player_stat(market, _priced(), "starter", measured, "x")["1.5"]["over"]

    assert found["Bet365"]["market_chance"] == pytest.approx(0.5**1.07, abs=1e-4)


def test_another_rule_s_price_is_converted_before_it_is_used_as_a_reference() -> None:
    # Sky Bet at 2.5 under a rule the model makes 0.4, judged against Bet365's rule at 0.5:
    # 1/2.5 x 0.5/0.4 = 0.5, so it counts as a like-for-like 2.0.
    market = {"1.5": {"Bet365": 2.2, "Sky Bet": 2.5, "others": [2.0, 2.0]}}

    found = gate.judge_player_stat(market, _priced(), "unconfirmed", PLAIN, "x")["1.5"]["over"]

    assert found["Bet365"]["other_books"] == 3
    assert found["Bet365"]["market_chance"] == pytest.approx(0.5)
    assert found["Bet365"]["next_best_elsewhere"] == pytest.approx(2.0)


def test_no_bet_where_it_stands_on_any_part_until_he_is_confirmed_to_start() -> None:
    market = {"1.5": {"Sky Bet": 3.0, "others": [2.0, 2.0, 2.0]}}

    found = gate.judge_player_stat(market, _priced(), "unconfirmed", PLAIN, "x")["1.5"]["over"]

    assert found["Sky Bet"]["passes"] is False
    assert "starting XI" in found["Sky Bet"]["reason"]


def test_a_bet_that_is_void_for_a_benched_player_is_not_judged() -> None:
    priced = _priced()
    priced["prices"][MUST] = "void: he does not start"
    market = {"1.5": {"Bet365": 3.0, "others": [2.0, 2.0, 2.0]}}

    found = gate.judge_player_stat(market, priced, "bench", PLAIN, "x")["1.5"]["over"]

    assert found["Bet365"] == {"price": 3.0, "passes": False, "reason": "void: he does not start"}


@pytest.mark.parametrize(
    ("market", "message"),
    [
        ({"1.5": {"Betfred": 2.0, "others": [2.0, 2.0, 2.0]}}, "not among the bookmakers"),
        ({"2.5": {"Bet365": 2.0, "others": [2.0, 2.0, 2.0]}}, "was not priced"),
        ({"1.5": {"Bet365": 1.0, "others": [2.0, 2.0, 2.0]}}, "must be a number"),
        ({"1.5": {"Bet365": 2.0, "others": [2.0, "2.0", 2.0]}}, "must be a number"),
        ({"two": {"Bet365": 2.0}}, "not a line"),
        ({"1.5": [2.0]}, "must be an object"),
    ],
)
def test_a_malformed_market_block_is_refused_with_the_field_named(market, message) -> None:
    with pytest.raises(ValueError, match=message):
        gate.judge_player_stat(market, _priced(), "starter", PLAIN, "x")


def test_a_two_way_team_price_is_judged_against_the_consensus_with_the_margin_out() -> None:
    market = {
        "13.5": {
            "over": {"Bet365": 1.85},
            "under": {"Bet365": 2.2, "Sky Bet": 1.9},
            "consensus": {"over": 1.9, "under": 1.9, "books": 5},
        }
    }
    lines = {"13.5": {"p_over": 0.45}}

    found = gate.judge_team_stat(market, lines, PLAIN, "x")["13.5"]

    under = found["under"]["Bet365"]
    assert under["market_chance"] == 0.5 and under["model_chance"] == 0.55
    assert under["edge"] == pytest.approx(2.2 * 0.505 - 1, abs=1e-4)
    assert under["passes"] is True
    assert found["under"]["Sky Bet"]["passes"] is False
    assert found["over"]["Bet365"]["passes"] is False


def test_a_thin_consensus_gives_no_market_chance() -> None:
    market = {
        "13.5": {"under": {"Bet365": 2.4}, "consensus": {"over": 1.9, "under": 1.9, "books": 3}}
    }

    found = gate.judge_team_stat(market, {"13.5": {"p_over": 0.45}}, PLAIN, "x")["13.5"]

    assert found["under"]["Bet365"]["passes"] is False
    assert "needed for a market chance" in found["under"]["Bet365"]["reason"]


def test_an_over_only_team_price_uses_the_other_bookmakers_like_a_player_price() -> None:
    market = {"4.5": {"Bet365": 2.4, "Sky Bet": 2.0, "others": [1.95, 1.9]}}

    found = gate.judge_team_stat(market, {"4.5": {"p_over": 0.45}}, PLAIN, "x")["4.5"]["over"]

    assert found["Bet365"]["market_chance"] == 0.5 and found["Bet365"]["passes"] is True
    assert found["Sky Bet"]["next_best_elsewhere"] == 2.4
    assert found["Sky Bet"]["passes"] is False


def _request_with_markets() -> dict:
    request = json.loads(FIXTURE.read_text(encoding="utf-8"))
    player = request["players"][0]
    stat = next(iter(player["stats"]))
    line = str(float(player["stats"][stat].get("lines", [0.5])[0]))
    player["stats"][stat]["market"] = {line: {"Bet365": 50.0, "others": [1.5, 1.5, 1.5]}}
    return request


def test_the_command_judges_prices_given_in_the_request_and_counts_what_passed() -> None:
    reply, status = cli.run(json.dumps(_request_with_markets()))

    assert status == 0, reply["error"]
    summary = reply["data"]["gate"]
    assert summary["judged"] == 1 and summary["passed_count"] == 1
    assert summary["passed"][0]["book"] == "Bet365"
    assert summary["market_weight"] == shipped.load().gate.market_weight


def test_a_request_without_market_prices_is_priced_exactly_as_before() -> None:
    reply, status = cli.run(FIXTURE.read_text(encoding="utf-8"))

    assert status == 0
    assert "gate" not in reply["data"]
    assert all("gate" not in stat for p in reply["data"]["players"] for stat in p["stats"].values())


def test_market_prices_cannot_be_judged_without_gate_settings() -> None:
    request = _request_with_markets()
    raw = json.loads(shipped.DEFAULT_PATH.read_text(encoding="utf-8"))
    old = shipped.parse({key: value for key, value in raw.items() if key != "gate"})
    priced = copy.deepcopy(cli.run(FIXTURE.read_text(encoding="utf-8"))[0]["data"])

    with pytest.raises(ValueError, match="no gate settings"):
        gate.judge_match(request, priced, old.gate)


def test_a_market_for_a_team_stat_that_was_not_priced_is_refused() -> None:
    request = json.loads(FIXTURE.read_text(encoding="utf-8"))
    request["teams"]["home"]["market"] = {"throw_ins": {"20.5": {"Bet365": 2.0}}}

    reply, status = cli.run(json.dumps(request))

    assert status == 1 and "were not priced" in reply["error"]


def test_a_final_chance_of_zero_is_no_bet_not_a_crash() -> None:
    all_model = GateConstants(0.0, 0.03, 1.0, 3, 0.10)

    found = gate.verdict(2.0, 0.0, Reference(0.5, 3, next_best=2.0), all_model)

    assert found["passes"] is False and "bet_at_or_better" not in found


def test_a_model_chance_of_zero_leaves_the_other_rule_s_price_out_of_the_reference() -> None:
    market = {"1.5": {"Bet365": 9.0, "Sky Bet": 2.5, "others": [8.0, 8.0, 8.0]}}

    found = gate.judge_player_stat(market, _priced(must=0.0), "starter", PLAIN, "x")["1.5"]["over"]

    assert found["Bet365"]["other_books"] == 3
    assert found["Bet365"]["passes"] is False


def test_no_other_prices_at_all_is_no_market_chance_whatever_the_setting() -> None:
    lenient = GateConstants(0.9, 0.03, 1.0, 0, 0.10)

    found = gate.judge_player_stat({"1.5": {"Bet365": 2.0}}, _priced(), "starter", lenient, "x")

    assert found["1.5"]["over"]["Bet365"]["passes"] is False


def test_the_margin_comes_off_the_other_book_s_price_before_its_rule_is_converted() -> None:
    measured = GateConstants(0.9, 0.03, 1.07, 1, 0.10)
    market = {"1.5": {"Bet365": 2.2, "Sky Bet": 2.5}}

    found = gate.judge_player_stat(market, _priced(), "starter", measured, "x")["1.5"]["over"]

    assert found["Bet365"]["market_chance"] == pytest.approx(0.4**1.07 * 0.5 / 0.4, abs=1e-4)


def test_the_same_line_written_twice_is_refused() -> None:
    market = {"1.5": {"Bet365": 2.0}, "1.50": {"Bet365": 9.0}}

    with pytest.raises(ValueError, match="more than once"):
        gate.judge_player_stat(market, _priced(), "starter", PLAIN, "x")


def test_every_price_in_an_entry_is_checked_even_when_the_judged_book_is_not_eligible() -> None:
    market = {"1.5": {"Sky Bet": 3.0, "Betfred": 2.0, "others": [2.0, 2.0, 2.0]}}

    with pytest.raises(ValueError, match="not among the bookmakers"):
        gate.judge_player_stat(market, _priced(), "unconfirmed", PLAIN, "x")


def test_pass_or_fail_agrees_with_the_edge_as_shown() -> None:
    # 2.0 x 0.51498 - 1 = 0.02996, shown as 0.03
    found = gate.verdict(2.0, 0.64980, Reference(0.5, 3, next_best=2.0), PLAIN)

    assert found["edge"] == 0.03 and found["passes"] is True


@pytest.mark.parametrize("empty", [None, {}])
def test_an_empty_market_block_changes_nothing(empty) -> None:
    request = json.loads(FIXTURE.read_text(encoding="utf-8"))
    request["teams"]["home"]["market"] = empty
    first = next(iter(request["players"][0]["stats"]))
    request["players"][0]["stats"][first]["market"] = empty

    reply, status = cli.run(json.dumps(request))
    plain, _ = cli.run(FIXTURE.read_text(encoding="utf-8"))

    assert status == 0, reply["error"]
    assert reply["data"] == plain["data"]
