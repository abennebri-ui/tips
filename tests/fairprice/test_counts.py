"""Tests for count distributions: the building block every fair price uses."""

import math

import numpy as np
import pytest
from scipy.stats import nbinom, poisson

from fairprice.counts import convolve, fair_odds, ladder, mix, p_over, pmf


def v4_p_over(mean: float, line: float, disp: float = 1.2) -> float:
    """The pricing function exactly as written in rules v4 (SKILL.md step 8)."""
    k = math.floor(line)
    if disp <= 1.02:
        return float(1 - poisson.cdf(k, mean))
    var = mean * disp
    r = mean**2 / (var - mean)
    p = r / (r + mean)
    return float(1 - nbinom.cdf(k, r, p))


@pytest.mark.unit
@pytest.mark.parametrize("mean", [0.4, 1.3, 2.7, 11.5])
@pytest.mark.parametrize("line", [0.5, 1.5, 2.5])
def test_reproduces_v4_function_at_dispersion_1_2(mean: float, line: float) -> None:
    # Arrange
    expected = v4_p_over(mean, line, 1.2)

    # Act
    actual = p_over(pmf(mean, 1.2), line)

    # Assert
    assert actual == pytest.approx(expected, abs=1e-7)


@pytest.mark.unit
@pytest.mark.parametrize("dispersion", [0.85, 0.93, 1.0, 1.04, 1.6])
def test_probabilities_sum_to_one_and_match_the_mean(dispersion: float) -> None:
    dist = pmf(3.2, dispersion)

    assert dist.sum() == pytest.approx(1.0, abs=1e-9)
    assert float(np.arange(len(dist)) @ dist) == pytest.approx(3.2, rel=1e-3)


@pytest.mark.unit
def test_underdispersed_counts_have_variance_below_the_mean() -> None:
    dist = pmf(2.0, 0.9)
    values = np.arange(len(dist))
    variance = float(((values - 2.0) ** 2) @ dist)

    assert variance < 2.0
    assert variance == pytest.approx(2.0 * 0.9, rel=0.05)


@pytest.mark.unit
def test_overdispersion_lowers_the_chance_of_one_or_more() -> None:
    poisson_chance = p_over(pmf(1.0, 1.0), 0.5)
    dispersed_chance = p_over(pmf(1.0, 1.5), 0.5)

    assert dispersed_chance < poisson_chance


@pytest.mark.unit
def test_ladder_is_monotone_and_priced_from_one_distribution() -> None:
    prices = ladder(pmf(2.4, 1.14), [0.5, 1.5, 2.5, 3.5])

    chances = [prices[line] for line in (0.5, 1.5, 2.5, 3.5)]
    assert chances == sorted(chances, reverse=True)
    assert all(0 < c < 1 for c in chances)


@pytest.mark.unit
def test_zero_mean_is_a_certain_zero() -> None:
    dist = pmf(0.0, 1.2)

    assert dist[0] == pytest.approx(1.0)
    assert p_over(dist, 0.5) == pytest.approx(0.0)


@pytest.mark.unit
@pytest.mark.parametrize(
    "mean,dispersion", [(-0.1, 1.0), (1.0, 0.0), (1.0, -1.0), (float("nan"), 1.0)]
)
def test_rejects_impossible_inputs(mean: float, dispersion: float) -> None:
    with pytest.raises(ValueError):
        pmf(mean, dispersion)


@pytest.mark.unit
def test_rejects_negative_line() -> None:
    with pytest.raises(ValueError):
        p_over(pmf(1.0, 1.0), -0.5)


@pytest.mark.unit
def test_convolve_adds_independent_counts() -> None:
    combined = convolve(pmf(1.0, 1.0), pmf(2.0, 1.0))

    assert p_over(combined, 2.5) == pytest.approx(p_over(pmf(3.0, 1.0), 2.5), abs=1e-6)


@pytest.mark.unit
def test_mix_weights_distributions() -> None:
    mixed = mix([(0.25, pmf(0.0, 1.0)), (0.75, pmf(2.0, 1.0))])

    assert mixed.sum() == pytest.approx(1.0)
    assert p_over(mixed, 0.5) == pytest.approx(0.75 * p_over(pmf(2.0, 1.0), 0.5))


@pytest.mark.unit
def test_mix_rejects_weights_that_do_not_sum_to_one() -> None:
    with pytest.raises(ValueError):
        mix([(0.5, pmf(1.0, 1.0)), (0.2, pmf(2.0, 1.0))])


@pytest.mark.unit
def test_fair_odds_is_the_reciprocal_and_guards_zero() -> None:
    assert fair_odds(0.4) == pytest.approx(2.5)
    assert fair_odds(0.0) == math.inf
    with pytest.raises(ValueError):
        fair_odds(1.2)
