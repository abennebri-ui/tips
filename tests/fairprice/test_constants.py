"""The shipped constants file loads, is complete, and bad files are refused."""

import copy
import json

import pytest

from fairprice import constants as shipped
from fairprice.settlement import Rule, lookup_rule

pytestmark = pytest.mark.unit

TEAM_STATS = {"shots", "sot", "corners", "fouls", "yellows"}
PLAYER_STATS = {"shots", "sot", "tackles", "fouls", "fouls_won"}
OUTFIELD = {"ST", "W", "AM", "CM", "FB", "CB"}


@pytest.fixture(scope="module")
def raw() -> dict:
    with shipped.DEFAULT_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


def test_shipped_file_has_every_stat_and_position() -> None:
    constants = shipped.load()

    assert set(constants.team) == TEAM_STATS
    assert set(constants.player) == PLAYER_STATS
    assert set(constants.minutes.starter) >= OUTFIELD
    assert set(constants.cards.given_fouls) >= OUTFIELD
    for stat in PLAYER_STATS:
        assert set(constants.player[stat].position_per90) >= OUTFIELD


def test_shipped_values_match_the_measurements() -> None:
    constants = shipped.load()

    assert constants.team["shots"].venue_home == pytest.approx(1.1078, abs=1e-4)
    assert constants.minutes.starter["ST"].p_full == pytest.approx(0.3472, abs=1e-4)
    assert constants.player["shots"].position_per90["ST"] == pytest.approx(2.4174, abs=1e-4)
    assert constants.cards.reference_cards_per_game == pytest.approx(4.405, abs=1e-3)


def test_every_block_states_its_source_and_security(raw: dict) -> None:
    blocks = [*raw["team"].values(), *raw["player"].values(), raw["minutes"], raw["cards"]]

    for block in blocks:
        assert block["source"]
        assert block["security"] in ("secure", "less_secure")
    for assumption in raw["assumptions"].values():
        assert assumption["basis"]


def test_probability_tables_sum_to_one_after_loading() -> None:
    constants = shipped.load()

    for row in constants.minutes.starter.values():
        assert sum(row.exit_probs) == pytest.approx(1.0, abs=1e-9)
    for bench in constants.minutes.bench.values():
        assert sum(bench.probs) == pytest.approx(1.0, abs=1e-9)


def test_drivers_point_at_team_stats_that_exist() -> None:
    constants = shipped.load()

    assert constants.drivers["tackles"] is None
    assert constants.drivers["fouls_won"].view == "opponent"
    for driver in constants.drivers.values():
        if driver is not None:
            assert driver.team_stat in constants.team


@pytest.mark.parametrize(
    ("bookmaker", "competition", "market", "expected"),
    [
        ("Bet365", "premier_league", "tackles", Rule.CARRY_OVER_MUST_START),
        ("Bet365", "la_liga", "shots", Rule.CARRY_OVER_MUST_START),
        ("Bet365", "la_liga", "tackles", Rule.MUST_START),
        ("Bet365", "eredivisie", "shots", Rule.MUST_START),
        ("Sky Bet", "serie_a", "fouls", Rule.CARRY_OVER_ANY_PART),
        ("Sky Bet", "eredivisie", "shots", Rule.ANY_PART),
        ("Paddy Power", "premier_league", "shots", Rule.CARRY_OVER_ANY_PART),
        ("Paddy Power", "la_liga", "shots", Rule.ANY_PART),
    ],
)
def test_shipped_settlement_table(
    bookmaker: str, competition: str, market: str, expected: Rule
) -> None:
    rule, source = lookup_rule(bookmaker, competition, market, shipped.load().rules)

    assert rule is expected
    assert source


def test_backtest_verdicts_in_the_file_do_not_disturb_loading(raw: dict) -> None:
    marked = {**raw, "backtest": {"pass_mark": "x", "player": {}, "team": {}}}

    assert shipped.parse(marked) == shipped.parse(raw)


def test_missing_key_is_refused(raw: dict) -> None:
    broken = copy.deepcopy(raw)
    del broken["team"]["shots"]["dispersion"]

    with pytest.raises(ValueError, match="dispersion"):
        shipped.parse(broken)


def test_missing_block_is_refused(raw: dict) -> None:
    broken = {key: value for key, value in raw.items() if key != "cards"}

    with pytest.raises(ValueError, match="cards"):
        shipped.parse(broken)


def test_implausible_value_is_refused(raw: dict) -> None:
    broken = copy.deepcopy(raw)
    broken["team"]["shots"]["venue_home"] = 11.0

    with pytest.raises(ValueError, match="plausible"):
        shipped.parse(broken)


def test_probabilities_that_do_not_add_up_are_refused(raw: dict) -> None:
    broken = copy.deepcopy(raw)
    broken["minutes"]["starter"]["ST"]["exit_probs"][0] += 0.2

    with pytest.raises(ValueError, match="add up"):
        shipped.parse(broken)


def test_unknown_driver_view_is_refused(raw: dict) -> None:
    broken = copy.deepcopy(raw)
    broken["player"]["shots"]["driver"]["view"] = "sideways"

    with pytest.raises(ValueError, match="view"):
        shipped.parse(broken)


def test_missing_file_is_reported(tmp_path) -> None:
    with pytest.raises(FileNotFoundError, match="constants file not found"):
        shipped.load(tmp_path / "nowhere.json")


@pytest.mark.parametrize(
    ("path", "value", "message"),
    [
        (("team", "shots", "shrink_k_for"), 0, "shrink_k_for"),
        (("team", "shots", "half_life"), 0, "half_life"),
        (("team", "shots", "odds_sup"), float("nan"), "odds_sup"),
        (("player", "shots", "shrink_k"), 0, "shrink_k"),
        (("player", "shots", "driver", "team_stat"), "nothing", "driver"),
        (("cards", "reference_cards_per_game"), 0, "reference_cards_per_game"),
        (("assumptions", "p_appear_if_benched", "value"), 7, "p_appear_if_benched"),
        (("assumptions", "one_sided_margin", "value"), -1, "one_sided_margin"),
        (("gate", "market_weight", "value"), 1.2, "market_weight"),
        (("gate", "threshold", "value"), -0.01, "threshold"),
        (("gate", "anchor_power", "value"), 3.0, "anchor_power"),
        (("gate", "min_other_books", "value"), 2.5, "min_other_books"),
        (("gate", "min_other_books", "value"), 0, "min_other_books"),
    ],
)
def test_implausible_constants_are_refused(raw: dict, path, value, message) -> None:
    broken = copy.deepcopy(raw)
    target = broken
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value

    with pytest.raises(ValueError, match=message):
        shipped.parse(broken)


def test_rule_lookup_ignores_letter_case() -> None:
    constants = shipped.load()

    rule, _ = lookup_rule("bet365", "Premier_League", "Shots", constants.rules)

    assert rule is Rule.CARRY_OVER_MUST_START


def test_the_shipped_file_carries_the_gate_the_owner_chose() -> None:
    gate = shipped.load().gate

    assert gate is not None
    assert gate.market_weight == 0.9 and gate.threshold == 0.03
    assert gate.min_other_books == 3
    assert 1.0 < gate.anchor_power < 1.2


def test_a_file_from_before_the_gate_still_loads(raw: dict) -> None:
    older = {key: value for key, value in raw.items() if key != "gate"}

    assert shipped.parse(older).gate is None
