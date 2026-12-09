"""Pricing one match end to end from a request dictionary."""

import copy
import json
from pathlib import Path

import pytest

from fairprice import constants as shipped
from fairprice.price import VOID_IF_BENCHED, price_match

pytestmark = pytest.mark.unit

FIXTURE = Path(__file__).parent / "fixtures" / "example_batch.json"


@pytest.fixture(scope="module")
def constants() -> shipped.Constants:
    return shipped.load()


@pytest.fixture
def request_data() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def _player(reply: dict, name: str) -> dict:
    return next(p for p in reply["players"] if p["name"] == name)


def test_team_lines_are_priced_from_one_distribution(request_data, constants) -> None:
    reply = price_match(request_data, constants)

    shots = reply["teams"]["home"]["shots"]
    assert shots["used_match_odds"] is True
    assert shots["lines"]["12.5"]["p_over"] > shots["lines"]["14.5"]["p_over"]
    for line in shots["lines"].values():
        assert 1 / line["fair_over"] + 1 / line["fair_under"] == pytest.approx(1.0, abs=1e-3)


def test_favourite_at_home_is_expected_to_outshoot_the_visitors(request_data, constants) -> None:
    reply = price_match(request_data, constants)

    assert reply["teams"]["home"]["shots"]["mean"] > reply["teams"]["away"]["shots"]["mean"]


def test_without_odds_the_base_mean_is_used_and_flagged(request_data, constants) -> None:
    del request_data["odds"]

    reply = price_match(request_data, constants)

    shots = reply["teams"]["home"]["shots"]
    assert shots["used_match_odds"] is False
    assert shots["mean"] == shots["mean_without_odds"]
    striker = _player(reply, "Example Striker")["stats"]["shots"]
    assert any("no match odds" in warning for warning in striker["warnings"])


def test_ladder_falls_as_the_line_rises(request_data, constants) -> None:
    reply = price_match(request_data, constants)

    for prices in _player(reply, "Example Striker")["stats"]["shots"]["prices"].values():
        chances = [prices[line]["p_over"] for line in ("0.5", "1.5", "2.5", "3.5")]
        assert chances == sorted(chances, reverse=True)
        assert all(0 < chance < 1 for chance in chances)


def test_carry_over_is_never_less_likely_than_own_count(request_data, constants) -> None:
    request_data["players"][0]["rules"] = {"Bet365": {"shots": "must_start"}}

    reply = price_match(request_data, constants)

    prices = _player(reply, "Example Striker")["stats"]["shots"]["prices"]
    for line in ("0.5", "1.5", "2.5"):
        assert prices["carry_over_any_part"][line]["p_over"] > prices["must_start"][line]["p_over"]


def test_each_bookmaker_gets_its_rule_and_the_source(request_data, constants) -> None:
    reply = price_match(request_data, constants)

    by_bookmaker = _player(reply, "Example Striker")["stats"]["shots"]["by_bookmaker"]
    assert by_bookmaker["Bet365"]["rule"] == "carry_over_must_start"
    assert by_bookmaker["Sky Bet"]["rule"] == "carry_over_any_part"
    assert by_bookmaker["Paddy Power"]["rule"] == "carry_over_any_part"
    assert all(entry["rule_source"] for entry in by_bookmaker.values())


def test_rule_stated_on_the_market_overrides_the_table(request_data, constants) -> None:
    reply = price_match(request_data, constants)

    winger = _player(reply, "Example Winger")["stats"]["shots"]
    assert winger["by_bookmaker"]["Bet365"] == {
        "rule": "must_start",
        "rule_source": "stated on the market",
    }


def test_benched_player_is_void_where_he_must_start(request_data, constants) -> None:
    reply = price_match(request_data, constants)

    prices = _player(reply, "Example Winger")["stats"]["shots"]["prices"]
    assert prices["must_start"] == VOID_IF_BENCHED
    assert 0 < prices["carry_over_any_part"]["0.5"]["p_over"] < 1


def test_starting_is_worth_more_than_coming_off_the_bench(request_data, constants) -> None:
    benched = price_match(request_data, constants)
    request_data["players"][2]["status"] = "starter"
    started = price_match(request_data, constants)

    def over(reply: dict) -> float:
        prices = _player(reply, "Example Winger")["stats"]["shots"]["prices"]
        return prices["carry_over_any_part"]["0.5"]["p_over"]

    assert over(started) > over(benched)


def test_unconfirmed_player_sits_between_starting_and_the_bench(request_data, constants) -> None:
    def tackle_chance(status: str) -> float:
        data = copy.deepcopy(request_data)
        data["competition"] = "eredivisie"
        data["players"][1]["status"] = status
        reply = price_match(data, constants)
        prices = _player(reply, "Example Midfielder")["stats"]["tackles"]["prices"]
        return prices["any_part"]["1.5"]["p_over"]

    assert tackle_chance("bench") < tackle_chance("unconfirmed") < tackle_chance("starter")


def test_unconfirmed_player_needs_a_chance_of_starting(request_data, constants) -> None:
    del request_data["players"][1]["p_start"]

    with pytest.raises(ValueError, match="p_start"):
        price_match(request_data, constants)


def test_card_is_priced_from_fouls_at_one_line(request_data, constants) -> None:
    reply = price_match(request_data, constants)

    card = _player(reply, "Example Midfielder")["stats"]["card"]
    for prices in card["prices"].values():
        assert list(prices) == ["0.5"]
        assert 0.02 < prices["0.5"]["p_over"] < 0.6


def test_stricter_referee_raises_the_card_chance(request_data, constants) -> None:
    lenient = copy.deepcopy(request_data)
    lenient["referee"]["cards_per_game"] = 3.0
    strict = copy.deepcopy(request_data)
    strict["referee"]["cards_per_game"] = 6.0

    def chance(data: dict) -> float:
        card = _player(price_match(data, constants), "Example Midfielder")["stats"]["card"]
        return next(iter(card["prices"].values()))["0.5"]["p_over"]

    assert chance(strict) > chance(lenient)


def test_card_without_league_or_referee_is_flagged(request_data, constants) -> None:
    del request_data["league_cards_per_game"]

    reply = price_match(request_data, constants)

    card = _player(reply, "Example Midfielder")["stats"]["card"]
    assert any("reference level" in warning for warning in card["warnings"])


def test_tackles_use_the_opponent_figure_when_given(request_data, constants) -> None:
    with_figure = price_match(request_data, constants)
    del request_data["teams"]["home"]["opponent_ratios"]
    without = price_match(request_data, constants)

    adjusted = _player(with_figure, "Example Midfielder")["stats"]["tackles"]
    plain = _player(without, "Example Midfielder")["stats"]["tackles"]
    assert adjusted["match_factor"] != 1.0
    assert plain["match_factor"] == 1.0
    assert any("no opponent figure" in warning for warning in plain["warnings"])


def test_season_averages_can_stand_in_for_match_rows(request_data, constants) -> None:
    request_data["teams"]["home"]["history"]["fouls"] = {
        "made_per_match": 12.4,
        "conceded_per_match": 10.1,
        "matches": 14,
        "home_matches": 7,
    }

    reply = price_match(request_data, constants)

    fouls = reply["teams"]["home"]["fouls"]
    assert fouls["mean_without_odds"] > request_data["teams"]["home"]["league_avg"]["fouls"] * 0.98


def test_season_averages_need_all_three_fields(request_data, constants) -> None:
    request_data["teams"]["home"]["history"]["fouls"] = {"made_per_match": 12.4}

    with pytest.raises(ValueError, match="matches"):
        price_match(request_data, constants)


def test_mechanism_factor_moves_the_price_and_is_flagged(request_data, constants) -> None:
    plain = price_match(request_data, constants)
    request_data["players"][0]["stats"]["shots"]["mechanism_factor"] = 0.8
    cut = price_match(request_data, constants)

    before = _player(plain, "Example Striker")["stats"]["shots"]
    after = _player(cut, "Example Striker")["stats"]["shots"]
    assert after["match_factor"] == pytest.approx(before["match_factor"] * 0.8, abs=1e-3)
    assert any("mechanism factor" in warning for warning in after["warnings"])
    assert not any("mechanism factor" in warning for warning in before["warnings"])


def test_named_replacement_removes_the_unknown_replacement_warning(request_data, constants) -> None:
    request_data["players"][0]["replacement"] = {"shots": 3.1}

    reply = price_match(request_data, constants)

    striker = _player(reply, "Example Striker")["stats"]["shots"]
    assert not any("replacement unknown" in warning for warning in striker["warnings"])


def test_less_secure_stats_are_marked(request_data, constants) -> None:
    reply = price_match(request_data, constants)

    assert _player(reply, "Example Striker")["stats"]["shots"]["security"] == "less_secure"
    assert _player(reply, "Example Midfielder")["stats"]["fouls"]["security"] == "secure"


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda d: d.pop("competition"), "competition"),
        (lambda d: d.pop("teams"), "teams"),
        (lambda d: d["teams"]["home"]["league_avg"].update(throw_ins=20), "unknown team stat"),
        (lambda d: d["players"][0]["stats"].update(dribbles={}), "unknown player stat"),
        (lambda d: d["players"][0].update(team="neutral"), "team must be one of"),
        (lambda d: d["players"][0].update(position="LIBERO"), "unknown position"),
        (lambda d: d["players"][0].pop("stats"), "stats"),
        (lambda d: d["odds"].pop("draw"), "draw"),
        (lambda d: d["players"][0]["stats"]["shots"].update(history=[[90, 2]]), "rows of"),
        (lambda d: d["teams"]["home"]["history"].update(shots=[[12, 9]]), "rows of"),
        (lambda d: d.update(bookmakers=["Corner Shop"]), "no settlement rule"),
    ],
)
def test_bad_requests_are_refused_with_a_clear_message(
    request_data, constants, mutate, message
) -> None:
    mutate(request_data)

    with pytest.raises(ValueError, match=message):
        price_match(request_data, constants)


@pytest.mark.parametrize(
    ("path", "value", "message"),
    [
        (("teams", "home", "history"), None, "teams.home.history"),
        (("teams", "home", "league_avg"), [1], "league_avg"),
        (("teams", "home", "league_avg", "shots"), "12", "league_avg"),
        (("teams", "home", "league_avg", "shots"), 1e12, "league_avg"),
        (("players",), ["x"], "player"),
        (("players", 0, "rules"), "x", "rules"),
        (("players", 0, "starts"), float("inf"), "starts"),
        (("players", 0, "stats", "shots", "last_season"), "x", "last_season"),
        (("players", 0, "stats", "shots", "lines"), [2], "end in .5"),
        (("players", 0, "stats", "shots", "mechanism_factor"), 3, "mechanism_factor"),
        (("bookmakers",), [], "bookmakers"),
        (("bookmakers",), "Bet365", "bookmakers"),
        (("bookmakers",), [1], "bookmakers"),
        (("teams", "home", "lines"), {"foo": [1.5]}, "foo"),
    ],
)
def test_malformed_requests_are_refused_with_a_reason(
    request_data, constants, path, value, message
) -> None:
    target = request_data
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value

    with pytest.raises(ValueError, match=message):
        price_match(request_data, constants)


def test_history_flag_must_be_a_real_true_or_false(request_data, constants) -> None:
    request_data["players"][0]["stats"]["shots"]["history"][0][2] = "false"

    with pytest.raises(ValueError, match="true or false"):
        price_match(request_data, constants)


def test_history_minutes_must_be_finite(request_data, constants) -> None:
    request_data["players"][0]["stats"]["shots"]["history"][0][0] = float("nan")

    with pytest.raises(ValueError, match="history"):
        price_match(request_data, constants)


def test_p_start_is_checked_under_every_rule(request_data, constants) -> None:
    player = request_data["players"][0]
    player.update(status="unconfirmed", p_start=5)
    player["rules"] = {
        book: {"shots": "must_start", "sot": "must_start"}
        for book in ("Bet365", "Sky Bet", "Paddy Power")
    }

    with pytest.raises(ValueError, match="p_start"):
        price_match(request_data, constants)


def test_unconfirmed_must_start_price_says_it_assumes_he_starts(request_data, constants) -> None:
    player = request_data["players"][0]
    player.update(status="unconfirmed", p_start=0.7)

    reply = price_match(request_data, constants)

    shots = _player(reply, player["name"])["stats"]["shots"]
    assert any("void if he does not start" in warning for warning in shots["warnings"])


def test_bench_chance_reported_is_the_one_priced(request_data, constants) -> None:
    reply = price_match(request_data, constants)

    reported = reply["assumptions"]["p_appear_if_benched"]
    assert all(row.p_appear == reported for row in constants.minutes.bench.values())


def test_reply_does_not_report_the_retired_flat_margin(request_data, constants) -> None:
    reply = price_match(request_data, constants)

    assert "one_sided_margin" not in reply["assumptions"]
