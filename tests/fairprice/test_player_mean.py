"""Tests for the player's rate per 90 and the match factor."""

import pytest

from fairprice.player_mean import (
    PlayerMatch,
    PlayerStatConstants,
    match_factor,
    own_rate,
    player_rate,
    prior_per90,
)


def starts(count: float, n: int, minutes: float = 90.0) -> list[PlayerMatch]:
    return [PlayerMatch(minutes, count, True) for _ in range(n)]


@pytest.mark.unit
def test_no_matches_returns_the_position_prior(player_shots: PlayerStatConstants) -> None:
    rate = player_rate("ST", [], player_shots)

    assert rate.per90 == pytest.approx(2.8)
    assert rate.exposure_90s == 0.0


@pytest.mark.unit
def test_many_matches_return_close_to_his_own_rate(player_shots: PlayerStatConstants) -> None:
    quiet = dataclass_with_long_memory(player_shots)

    rate = player_rate("ST", starts(1.0, 200), quiet)

    assert rate.per90 == pytest.approx(1.0, abs=0.08)


def dataclass_with_long_memory(constants: PlayerStatConstants) -> PlayerStatConstants:
    import dataclasses

    return dataclasses.replace(constants, half_life=1000.0)


@pytest.mark.unit
def test_shrinks_toward_the_prior_with_few_matches(player_shots: PlayerStatConstants) -> None:
    rate = player_rate("CM", starts(3.0, 4), player_shots)

    assert 1.0 < rate.per90 < 3.0


@pytest.mark.unit
def test_sub_appearances_are_left_out_of_his_rate(player_shots: PlayerStatConstants) -> None:
    history = starts(1.0, 5) + [PlayerMatch(10.0, 3.0, False)] * 5

    own, exposure = own_rate(history, player_shots.half_life)

    assert own == pytest.approx(1.0)
    assert exposure < 5.0


@pytest.mark.unit
def test_last_season_moves_the_prior_but_not_all_the_way(player_shots: PlayerStatConstants) -> None:
    prior = prior_per90("CM", player_shots, last_season_minutes=2700.0, last_season_count=90.0)

    assert 1.0 < prior < 3.0


@pytest.mark.unit
def test_penalty_taker_gets_the_stated_add_on(player_shots: PlayerStatConstants) -> None:
    plain = player_rate("ST", starts(2.0, 10), player_shots)
    taker = player_rate("ST", starts(2.0, 10), player_shots, is_penalty_taker=True)

    assert taker.per90 - plain.per90 == pytest.approx(0.12)


@pytest.mark.unit
def test_ten_percent_higher_team_mean_raises_the_player_mean_ten_percent() -> None:
    assert match_factor(odds_multiplier=1.10) / match_factor() == pytest.approx(1.10)


@pytest.mark.unit
def test_match_factor_applies_elasticity_and_bounds() -> None:
    assert match_factor(opponent_ratio=1.21, opponent_elasticity=0.5) == pytest.approx(1.1)
    assert match_factor(venue_factor=10.0) == pytest.approx(2.5)
    assert match_factor(venue_factor=0.01) == pytest.approx(0.4)
    with pytest.raises(ValueError):
        match_factor(opponent_ratio=0.0)


@pytest.mark.unit
def test_rejects_unknown_position_and_bad_history(player_shots: PlayerStatConstants) -> None:
    with pytest.raises(ValueError):
        player_rate("SWEEPER", [], player_shots)
    with pytest.raises(ValueError):
        player_rate("ST", [PlayerMatch(90.0, -1.0, True)], player_shots)
    with pytest.raises(ValueError):
        prior_per90("ST", player_shots, last_season_minutes=-5.0)
