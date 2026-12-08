"""The margin on the best price, measured as a power, and the market weight beside it."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from backtest.prices import anchor

pytestmark = pytest.mark.unit


def _lines(power: float, matches: int = 200, per_match: int = 30, model_noise: float = 0.15):
    """Lines whose true chance is the best price's implied chance raised to ``power``."""
    rng = np.random.default_rng(5)
    size = matches * per_match
    implied = rng.uniform(0.15, 0.85, size)
    truth = implied**power
    return pd.DataFrame(
        {
            "match_id": np.repeat(np.arange(matches), per_match),
            "best": 1.0 / implied,
            "p": np.clip(truth + rng.normal(0, model_noise, size), 0.02, 0.98),
            "hit": (rng.uniform(size=size) < truth).astype(int),
        }
    )


def test_a_power_of_one_leaves_the_implied_chance_as_it_is() -> None:
    assert anchor.power_chance(np.array([2.0, 4.0]), 1.0).tolist() == [0.5, 0.25]


def test_a_power_above_one_takes_more_off_long_prices_than_short_ones() -> None:
    short, long = anchor.power_chance(np.array([1.25, 5.0]), 1.1)

    assert 1 - short / 0.8 < 1 - long / 0.2


def test_the_fit_recovers_the_power_the_results_were_drawn_with() -> None:
    lines = _lines(power=1.10)

    fitted = anchor.fit_power(lines["best"].to_numpy(), lines["hit"].to_numpy())

    assert fitted == pytest.approx(1.10, abs=0.03)


def test_the_weight_goes_to_the_market_when_the_model_is_only_noise() -> None:
    lines = _lines(power=1.0, model_noise=0.3)
    market = anchor.power_chance(lines["best"].to_numpy(), 1.0)

    weight = anchor.fit_weight(market, lines["p"].to_numpy(), lines["hit"].to_numpy())

    assert weight >= 0.9


def test_measure_gives_each_figure_with_an_interval_around_it() -> None:
    measured = anchor.measure(_lines(power=1.08, matches=60))

    assert measured["lines"] == 1800 and measured["matches"] == 60
    low, high = measured["anchor_power_interval"]
    assert low <= measured["anchor_power"] <= high
    low, high = measured["market_weight_interval"]
    assert 0 <= low <= measured["market_weight"] <= high <= 1


def test_measure_is_the_same_on_every_run() -> None:
    lines = _lines(power=1.08, matches=30)

    assert anchor.measure(lines) == anchor.measure(lines)


def test_measure_refuses_lines_with_a_gap_in_them() -> None:
    lines = _lines(power=1.0, matches=5)
    lines.loc[3, "best"] = np.nan

    with pytest.raises(ValueError, match="missing"):
        anchor.measure(lines)


def test_measure_needs_more_than_one_match() -> None:
    with pytest.raises(ValueError, match="two matches"):
        anchor.measure(_lines(power=1.0, matches=1))


def test_a_fit_at_the_edge_of_the_range_searched_is_refused() -> None:
    with pytest.raises(ValueError, match="edge of the range"):
        anchor.measure(_lines(power=1.6, matches=30))
