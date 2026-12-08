"""Tests for the three settlement rules and the coverage lookup."""

import pytest

from fairprice.counts import p_over, pmf
from fairprice.minutes import MinutesConstants, certain, starter_minutes
from fairprice.settlement import Rule, RuleEntry, any_part, carry_over, lookup_rule, must_start

TABLE = (
    RuleEntry("Bet365", "premier_league", "*", Rule.CARRY_OVER_MUST_START),
    RuleEntry("Bet365", "*", "*", Rule.MUST_START),
    RuleEntry("Paddy Power", "premier_league", "*", Rule.CARRY_OVER_ANY_PART),
    RuleEntry("Paddy Power", "*", "*", Rule.ANY_PART),
)


@pytest.mark.unit
def test_all_rules_agree_for_a_player_certain_to_play_ninety() -> None:
    full = certain(90.0)
    own = must_start(2.0, full, 1.1)
    carried = carry_over(2.0, full, 1.1, replacement_per90=3.0)
    part = any_part(1.0, own, 0.5, pmf(0.4, 1.1))

    for line in (0.5, 1.5, 2.5):
        assert p_over(carried, line) == pytest.approx(p_over(own, line), abs=1e-9)
        assert p_over(part, line) == pytest.approx(p_over(own, line), abs=1e-9)


@pytest.mark.unit
def test_carry_over_is_never_below_must_start(minutes_constants: MinutesConstants) -> None:
    dist = starter_minutes("ST", minutes_constants)
    own = must_start(2.5, dist, 1.1)
    carried = carry_over(2.5, dist, 1.1, replacement_per90=3.0)

    for line in (0.5, 1.5, 2.5, 3.5):
        assert p_over(carried, line) >= p_over(own, line)


@pytest.mark.unit
def test_carry_over_gap_for_a_striker_is_a_few_points(minutes_constants: MinutesConstants) -> None:
    dist = starter_minutes("ST", minutes_constants)
    gap = p_over(carry_over(2.5, dist, 1.1, 3.0), 1.5) - p_over(must_start(2.5, dist, 1.1), 1.5)

    assert 0.02 < gap < 0.15


@pytest.mark.unit
def test_any_part_before_lineups_sits_between_starter_and_bench_prices() -> None:
    starter = pmf(2.0, 1.1)
    bench = pmf(0.5, 1.1)

    blended = any_part(0.7, starter, 0.6, bench)

    assert p_over(bench, 0.5) < p_over(blended, 0.5) < p_over(starter, 0.5)


@pytest.mark.unit
def test_any_part_rejects_a_player_who_cannot_play() -> None:
    with pytest.raises(ValueError):
        any_part(0.0, pmf(1.0, 1.0), 0.0, pmf(1.0, 1.0))
    with pytest.raises(ValueError):
        any_part(1.2, pmf(1.0, 1.0), 0.5, pmf(1.0, 1.0))


@pytest.mark.unit
def test_negative_rates_are_rejected() -> None:
    with pytest.raises(ValueError):
        must_start(-1.0, certain(90.0), 1.0)
    with pytest.raises(ValueError):
        carry_over(1.0, certain(60.0), 1.0, replacement_per90=-0.5)


@pytest.mark.unit
def test_lookup_returns_the_owner_reported_rule_and_first_match_wins() -> None:
    assert lookup_rule("bet365", "premier_league", "shots", TABLE)[0] is Rule.CARRY_OVER_MUST_START
    assert lookup_rule("Bet365", "championship", "tackles", TABLE)[0] is Rule.MUST_START
    assert lookup_rule("Paddy Power", "la_liga", "shots", TABLE) == (
        Rule.ANY_PART,
        "owner-reported",
    )


@pytest.mark.unit
def test_rule_stated_on_the_market_overrides_the_table() -> None:
    rule, source = lookup_rule("Bet365", "premier_league", "shots", TABLE, override="must_start")

    assert rule is Rule.MUST_START
    assert source == "stated on the market"


@pytest.mark.unit
def test_unknown_bookmaker_is_an_error_not_a_guess() -> None:
    with pytest.raises(ValueError, match="no settlement rule"):
        lookup_rule("Betfred", "premier_league", "shots", TABLE)


@pytest.mark.unit
def test_rules_know_what_they_carry_and_require() -> None:
    assert Rule.CARRY_OVER_ANY_PART.carries_over and not Rule.CARRY_OVER_ANY_PART.needs_start
    assert Rule.MUST_START.needs_start and not Rule.MUST_START.carries_over
