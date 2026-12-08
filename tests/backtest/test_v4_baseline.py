"""The old arithmetic is reproduced as the v4 skill text states it."""

import pytest
from scipy.stats import nbinom, poisson

from backtest import v4_baseline as v4

pytestmark = pytest.mark.unit


def test_p_over_matches_the_v4_formula_for_negative_binomial() -> None:
    mean, disp = 2.4, 1.2
    size = mean**2 / (mean * disp - mean)

    assert v4.p_over(mean, 1.5) == pytest.approx(1 - nbinom.cdf(1, size, size / (size + mean)))


def test_p_over_uses_poisson_at_dispersion_one() -> None:
    assert v4.p_over(1.3, 0.5, disp=1.0) == pytest.approx(1 - poisson.cdf(0, 1.3))


def test_p_over_of_a_zero_mean_is_zero() -> None:
    assert v4.p_over(0.0, 0.5) == 0.0


def test_team_mean_uses_venue_and_ten_match_shrink() -> None:
    mean = v4.team_mean(12.0, True, team_for=15.0, opponent_against=12.0, matches=10)

    assert mean == pytest.approx(12.0 * 1.08 * (1 + 0.5 * 0.25))


def test_away_side_gets_the_away_factor() -> None:
    assert v4.team_mean(12.0, False, 12.0, 12.0, 20) == pytest.approx(12.0 * 0.92)


def test_player_rate_shrinks_by_games_played() -> None:
    history = [(90.0, 3.0)] * 10

    rate = v4.player_rate("shots", history, prior_per90=2.0)

    assert rate == pytest.approx((10 * 3.0 + 10 * 2.0) / 20)


def test_shots_on_target_shrink_harder_than_shots() -> None:
    history = [(90.0, 3.0)] * 10

    assert v4.player_rate("sot", history, 1.0) < v4.player_rate("shots", history, 1.0)


def test_expected_minutes_is_the_plain_average() -> None:
    assert v4.expected_minutes([(90.0, 1.0), (60.0, 0.0)]) == 75.0


def test_player_mean_scales_with_minutes_and_team_factor() -> None:
    assert v4.player_mean(2.0, 45.0, team_factor=1.1) == pytest.approx(1.1)


@pytest.mark.parametrize(
    "call",
    [
        lambda: v4.p_over(-1.0, 0.5),
        lambda: v4.team_mean(0.0, True, 1.0, 1.0, 5),
        lambda: v4.player_rate("dribbles", [], 1.0),
        lambda: v4.expected_minutes([]),
        lambda: v4.player_mean(1.0, 90.0, team_factor=0.0),
    ],
)
def test_bad_inputs_are_refused(call) -> None:
    with pytest.raises(ValueError):
        call()
