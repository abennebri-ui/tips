"""Margins measured on results, and the gate rule fixed in advance."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from backtest.prices import gate, margin


def _bets(truth: str, matches: int = 60, per_match: int = 30, seed: int = 3) -> pd.DataFrame:
    """Simulated lines where either the market or the model knows the real chance."""
    rng = np.random.default_rng(seed)
    size = matches * per_match
    real = rng.uniform(0.2, 0.8, size)
    noisy = np.clip(real + rng.normal(0, 0.12, size), 0.03, 0.97)
    market, model = (real, noisy) if truth == "market" else (noisy, real)
    return pd.DataFrame(
        {
            "match_id": np.repeat(np.arange(matches), per_match),
            "date": np.repeat(pd.date_range("2026-11-01", periods=matches, freq="D"), per_match),
            "player": np.tile(np.arange(per_match), matches),
            "stat": "shots",
            "line": 0.5,
            "book": "Bet365",
            "price": 1.0 / market,
            "best": 1.0 / market,
            "p": model,
            "hit": (rng.uniform(size=size) < real).astype(int),
        }
    )


def test_band_label_puts_a_price_in_its_band() -> None:
    assert margin.band_label(1.44) == "1 to 1.5"
    assert margin.band_label(2.0) == "2 to 3"
    assert margin.band_label(7.0) == "3 and over"


def test_band_label_rejects_a_price_below_one() -> None:
    with pytest.raises(ValueError, match="below 1"):
        margin.band_label(0.9)


def test_margin_is_implied_chance_less_how_often_it_landed() -> None:
    bets = pd.DataFrame(
        {"match_id": range(10), "book": "Bet365", "price": 1.6, "hit": [1] * 5 + [0] * 5}
    )

    row = margin.margin_table(bets, ["book"]).iloc[0]

    assert row["implied"] == pytest.approx(62.5)
    assert row["observed"] == pytest.approx(50.0)
    assert row["margin"] == pytest.approx(12.5)
    assert row["overround"] == pytest.approx(0.25)


def test_margin_table_groups_by_price_band() -> None:
    bets = pd.DataFrame({"match_id": range(4), "price": [1.2, 1.3, 2.5, 4.0], "hit": [1, 1, 0, 0]})

    table = margin.margin_table(margin.with_band(bets), ["band"])

    assert table["band"].tolist() == ["1 to 1.5", "2 to 3", "3 and over"]
    assert table["n"].tolist() == [2, 1, 1]


def test_market_chance_removes_the_assumed_margin() -> None:
    assert gate.market_chance(pd.Series([2.0]), 0.07).iloc[0] == pytest.approx(0.465)


def test_market_chance_rejects_an_impossible_margin() -> None:
    with pytest.raises(ValueError, match="margin"):
        gate.market_chance(pd.Series([2.0]), 1.5)


def test_fitted_weight_is_high_when_the_market_knows_best() -> None:
    assert gate.fit_weight(_bets("market"), margin=0.0) > 0.8


def test_fitted_weight_is_low_when_the_model_knows_best() -> None:
    assert gate.fit_weight(_bets("model"), margin=0.0) < 0.2


def test_fit_weight_needs_bets() -> None:
    with pytest.raises(ValueError, match="no bets"):
        gate.fit_weight(_bets("model").iloc[:0], margin=0.0)


@pytest.mark.parametrize(("weight", "expected"), [(0.9, 0.4), (0.31, 0.4), (0.29, 0.2), (0.0, 0.2)])
def test_nearest_picks_the_closer_setting(weight: float, expected: float) -> None:
    assert gate.nearest(weight).market_weight == expected


def test_passed_keeps_only_bets_whose_edge_reaches_the_threshold() -> None:
    bets = pd.DataFrame({"price": [2.0, 2.0], "best": [2.0, 2.0], "p": [0.60, 0.50]})

    kept = gate.passed(bets, gate.Setting(0.2, 0.05), margin=0.0)

    assert kept["p"].tolist() == [0.60]
    assert kept["edge"].iloc[0] == pytest.approx(2.0 * (0.2 * 0.5 + 0.8 * 0.6) - 1.0)


def test_one_per_line_keeps_the_best_price_among_the_books() -> None:
    row = {
        "match_id": 1,
        "player": 9,
        "stat": "shots",
        "line": 0.5,
        "date": pd.Timestamp("2026-12-05"),
    }
    bets = pd.DataFrame(
        [{**row, "book": "Sky Bet", "price": 1.5}, {**row, "book": "Bet365", "price": 1.67}]
    )

    kept = gate.one_per_line(bets)

    assert kept[["book", "price"]].values.tolist() == [["Bet365", 1.67]]


def test_check_accepts_bets_that_land_as_often_as_promised() -> None:
    bets = pd.DataFrame({"match_id": range(100), "price": 2.0, "final": 0.5, "hit": [1, 0] * 50})

    result = gate.check(bets)

    assert result["accepted"] is True
    assert result["observed"] == pytest.approx(50.0)
    assert result["return_per_pound"] == pytest.approx(0.0)


def test_check_rejects_bets_that_land_far_less_often_than_promised() -> None:
    bets = pd.DataFrame(
        {"match_id": range(100), "price": 2.0, "final": 0.7, "hit": [1, 0, 0, 0] * 25}
    )

    assert gate.check(bets)["accepted"] is False


def test_check_rejects_a_handful_of_bets_that_all_lost() -> None:
    bets = pd.DataFrame({"match_id": range(4), "price": 2.0, "final": 0.5, "hit": 0})

    assert gate.check(bets)["accepted"] is False


def test_check_cannot_accept_bets_from_a_single_match() -> None:
    bets = pd.DataFrame({"match_id": [1, 1], "price": 2.0, "final": 0.5, "hit": [1, 0]})

    assert gate.check(bets)["accepted"] is False


def test_fit_weight_refuses_a_missing_price() -> None:
    bets = _bets("model").assign(best=np.nan)

    with pytest.raises(ValueError, match="missing"):
        gate.fit_weight(bets, margin=0.0)


def test_one_per_line_breaks_a_price_tie_by_bookmaker_name() -> None:
    row = {
        "match_id": 1,
        "player": 9,
        "stat": "shots",
        "line": 0.5,
        "date": pd.Timestamp("2026-12-05"),
        "price": 1.5,
    }
    bets = pd.DataFrame([{**row, "book": "Sky Bet"}, {**row, "book": "Bet365"}])

    assert gate.one_per_line(bets)["book"].tolist() == ["Bet365"]
    assert gate.one_per_line(bets.iloc[::-1])["book"].tolist() == ["Bet365"]


def test_check_of_no_bets_is_not_accepted() -> None:
    empty = pd.DataFrame({"match_id": [], "price": [], "final": [], "hit": []})

    assert gate.check(empty) == {"n": 0, "matches": 0, "accepted": False}


def test_halves_split_matches_by_date_without_overlap() -> None:
    first, second = gate.halves(_bets("model", matches=10))

    assert first["match_id"].nunique() == 5
    assert second["match_id"].nunique() == 5
    assert first["date"].max() < second["date"].min()


def test_decide_reports_the_fitted_weight_the_choice_and_both_records() -> None:
    result = gate.decide(_bets("model"), margin=0.0)

    assert result["chosen"] == gate.CANDIDATES[1].label
    assert set(result["second_half"]) == {setting.label for setting in gate.CANDIDATES}
    assert result["first_half_lines"] + result["second_half_lines"] == 60 * 30
