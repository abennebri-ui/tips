"""The bulk walk-forward helpers must agree with the library they stand in for."""

import numpy as np
import pandas as pd
import pytest

from fairprice.player_mean import PlayerMatch, own_rate
from fairprice.team_mean import TeamMatch, TeamStatConstants, raw_ratio
from measurement.walk import (
    pearson_dispersion,
    player_prior_rates,
    poisson_deviance,
    prior_weighted_sums,
    shrink,
    team_prior_ratios,
)


@pytest.mark.unit
def test_prior_sums_use_only_earlier_values() -> None:
    sums = prior_weighted_sums(np.array([1.0, 2.0, 4.0]), half_life=1.0, window=2)

    assert sums.tolist() == pytest.approx([0.0, 1.0, 2.0 + 0.5 * 1.0])
    with pytest.raises(ValueError):
        prior_weighted_sums(np.array([1.0]), 1.0, 0)


@pytest.mark.unit
def test_team_ratios_match_the_library(team_shots: TeamStatConstants) -> None:
    rng = np.random.default_rng(1)
    n = 30
    table = pd.DataFrame(
        {
            "lg": "E0",
            "season": 2024,
            "team": "A",
            "home": rng.integers(0, 2, n),
            "shots": rng.poisson(13, n).astype(float),
            "shots_ag": rng.poisson(11, n).astype(float),
        }
    )
    league_avg = float(table["shots"].mean())

    ratios = team_prior_ratios(table, "shots", 1.10, 0.90, team_shots.half_life, window=50)

    history = [
        TeamMatch(r.shots, r.shots_ag, bool(r.home)) for r in table.iloc[:20][::-1].itertuples()
    ]
    made, sample = raw_ratio(history, league_avg, team_shots, side="made")
    conceded, _ = raw_ratio(history, league_avg, team_shots, side="conceded")
    assert ratios.loc[20, "r_for"] == pytest.approx(made)
    assert ratios.loc[20, "r_ag"] == pytest.approx(conceded)
    assert ratios.loc[20, "n_for"] == pytest.approx(sample)
    assert ratios.loc[0, "r_for"] == 1.0 and ratios.loc[0, "n_for"] == 0.0


@pytest.mark.unit
def test_player_rates_match_the_library() -> None:
    rng = np.random.default_rng(2)
    n = 25
    starts = pd.DataFrame(
        {"pid": "p", "Min": rng.integers(45, 91, n).astype(float), "Sh": rng.poisson(2, n) * 1.0}
    )

    rates = player_prior_rates(starts, "Sh", half_life=15.0, window=20)

    history = [PlayerMatch(r.Min, r.Sh, True) for r in starts.iloc[4:24][::-1].itertuples()]
    own, exposure = own_rate(history, 15.0)
    assert rates.loc[24, "own"] == pytest.approx(own)
    assert rates.loc[24, "exposure"] == pytest.approx(exposure)
    assert rates.loc[0, "exposure"] == 0.0


@pytest.mark.unit
def test_scores_behave() -> None:
    observed = np.array([0.0, 1.0, 2.0, 5.0])

    assert poisson_deviance(observed, observed + 1e-12) == pytest.approx(0.0, abs=1e-6)
    assert poisson_deviance(observed, np.full(4, 2.0)) > 0
    assert pearson_dispersion(np.array([1.0, 3.0]), np.array([2.0, 2.0])) == pytest.approx(0.5)
    assert shrink(np.array([1.4]), np.array([10.0]), 10.0)[0] == pytest.approx(1.2)
