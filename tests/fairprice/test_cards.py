"""Tests for the player card chance."""

import pytest

from fairprice.cards import card_chance, either_carded, referee_factor
from fairprice.counts import pmf

GIVEN_FOULS = (0.04, 0.19, 0.29, 0.35)


@pytest.mark.unit
def test_more_fouls_mean_a_higher_card_chance() -> None:
    assert card_chance(pmf(2.0, 1.04), GIVEN_FOULS) > card_chance(pmf(0.6, 1.04), GIVEN_FOULS)


@pytest.mark.unit
def test_a_player_who_never_fouls_keeps_the_zero_foul_chance() -> None:
    assert card_chance(pmf(0.0, 1.0), GIVEN_FOULS) == pytest.approx(0.04)


@pytest.mark.unit
def test_ten_match_referee_sample_moves_the_level_by_about_a_ninth() -> None:
    factor = referee_factor(6.0, 10, 4.0, shrink_k=80.0)

    assert factor == pytest.approx(1 + (10 / 90) * 0.5)


@pytest.mark.unit
def test_level_factor_scales_and_is_capped() -> None:
    base = card_chance(pmf(1.2, 1.04), GIVEN_FOULS)

    assert card_chance(pmf(1.2, 1.04), GIVEN_FOULS, 1.2) == pytest.approx(base * 1.2)
    assert card_chance(pmf(1.2, 1.04), GIVEN_FOULS, 50.0) == pytest.approx(0.95)


@pytest.mark.unit
def test_carry_over_card_is_either_player() -> None:
    assert either_carded(0.2, 0.1) == pytest.approx(0.28)


@pytest.mark.unit
def test_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError):
        card_chance(pmf(1.0, 1.0), ())
    with pytest.raises(ValueError):
        card_chance(pmf(1.0, 1.0), (0.1, 1.4))
    with pytest.raises(ValueError):
        card_chance(pmf(1.0, 1.0), GIVEN_FOULS, 0.0)
    with pytest.raises(ValueError):
        referee_factor(4.0, 10, 0.0, 80.0)
    with pytest.raises(ValueError):
        either_carded(1.2, 0.1)
