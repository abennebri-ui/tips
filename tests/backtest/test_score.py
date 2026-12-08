"""Calibration scoring: reliability bins, errors grouped by match, and the pass mark."""

import numpy as np
import pandas as pd
import pytest

from backtest import score

pytestmark = pytest.mark.unit


def _simulated(shift: float, rows: int = 60_000, seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    truth = rng.uniform(0.05, 0.95, rows)
    return pd.DataFrame(
        {
            "p": np.clip(truth + shift, 0.001, 0.999),
            "hit": (rng.uniform(size=rows) < truth).astype(int),
            "match_id": rng.integers(0, 3000, rows),
        }
    )


def test_a_calibrated_model_passes() -> None:
    bins = score.reliability(_simulated(0.0))

    assert score.verdict(bins) == score.TRUST
    assert bins["gap"].abs().max() < 2.0


def test_a_model_five_points_out_fails() -> None:
    bins = score.reliability(_simulated(0.05))

    assert score.verdict(bins) == score.DO_NOT_TRUST


def test_a_small_miss_in_a_big_bin_is_caution() -> None:
    bins = score.reliability(_simulated(0.025))

    assert score.verdict(bins) == score.CAUTION


def test_errors_grouped_by_match_are_wider_when_a_match_moves_together() -> None:
    # Arrange: 200 matches of 20 lines each; every line in a match shares one outcome
    rng = np.random.default_rng(3)
    match = np.repeat(np.arange(200), 20)
    hit = np.repeat((rng.uniform(size=200) < 0.5).astype(float), 20)
    residual = hit - 0.5

    # Act
    grouped = score.clustered_se(residual, match)
    ungrouped = score.clustered_se(residual, np.arange(len(residual)))

    # Assert
    assert grouped > 3 * ungrouped


def test_summary_reports_gap_in_points_and_scores() -> None:
    table = pd.DataFrame(
        {
            "model": ["a"] * 4,
            "p": [0.5, 0.5, 0.5, 0.5],
            "hit": [1, 1, 1, 0],
            "match_id": [1, 1, 2, 2],
        }
    )

    out = score.summary(table, ["model"]).iloc[0]

    assert out["n"] == 4 and out["matches"] == 2
    assert out["predicted"] == pytest.approx(50.0)
    assert out["observed"] == pytest.approx(75.0)
    assert out["gap"] == pytest.approx(25.0)
    assert out["brier"] == pytest.approx(0.25)
    assert out["log_loss"] == pytest.approx(np.log(2))


def test_log_loss_does_not_blow_up_at_zero_or_one() -> None:
    assert np.isfinite(score.log_loss(np.array([0.0, 1.0]), np.array([1, 0])))


def test_empty_bins_are_left_out() -> None:
    table = pd.DataFrame({"p": [0.55, 0.56], "hit": [1, 0], "match_id": [1, 2]})

    bins = score.reliability(table)

    assert len(bins) == 1 and bins.iloc[0]["n"] == 2


def test_clustered_error_is_measured_around_the_mean_gap() -> None:
    # A constant miss in every match is a gap, not noise
    residual = np.full(8, 0.5)
    match = np.repeat(np.arange(4), 2)

    assert score.clustered_se(residual, match) == pytest.approx(0.0)


def test_clustered_error_of_two_opposite_matches() -> None:
    residual = np.array([1.0, 1.0, -1.0, -1.0])
    match = np.array([0, 0, 1, 1])

    # cluster sums 2 and -2, small-sample factor 2: sqrt(2 * 8) / 4
    assert score.clustered_se(residual, match) == pytest.approx(1.0)


def test_clustered_error_cannot_be_measured_from_one_match() -> None:
    assert score.clustered_se(np.array([0.2, -0.1]), np.array([7, 7])) == float("inf")
