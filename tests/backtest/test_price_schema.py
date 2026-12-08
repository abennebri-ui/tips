"""Pulled price rows are checked before anything is computed from them."""

import numpy as np
import pandas as pd
import pytest

from backtest.prices import schema

pytestmark = pytest.mark.unit


def _row(**changes) -> dict:
    row = {
        "match": "Hull City v Manchester United",
        "team": "Manchester United",
        "stat": "shots",
        "line": 1.5,
        "player": "Bruno Fernandes",
        "bet365": 1.18,
        "sky_bet": np.nan,
        "paddy_power": 1.17,
        "other": 1.14,
        "other_book": "BetMGM UK",
    }
    return {**row, **changes}


def test_a_well_formed_row_passes() -> None:
    rows = pd.DataFrame([_row()])

    assert schema.validate(rows) is rows


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"stat": "goals"}, "unknown stat"),
        ({"line": 2.0}, "half line"),
        ({"bet365": 0.9}, "outside"),
        (
            {"bet365": np.nan, "paddy_power": np.nan, "other": np.nan, "other_book": np.nan},
            "no price",
        ),
        ({"other_book": np.nan}, "come together"),
        ({"player": " "}, "missing player"),
    ],
)
def test_bad_rows_are_named_with_the_reason(changes, message) -> None:
    with pytest.raises(ValueError, match=message):
        schema.validate(pd.DataFrame([_row(**changes)]))


def test_repeated_rows_and_missing_columns_are_refused() -> None:
    with pytest.raises(ValueError, match="repeat"):
        schema.validate(pd.DataFrame([_row(), _row()]))
    with pytest.raises(ValueError, match="missing columns"):
        schema.validate(pd.DataFrame([_row()]).drop(columns="other"))


def test_read_checks_the_file(tmp_path) -> None:
    path = tmp_path / "prices.csv"
    pd.DataFrame([_row(), _row(player="Mason Mount", sky_bet="")]).to_csv(path, index=False)

    rows = schema.read(path)

    assert len(rows) == 2 and rows["bet365"].dtype == float


def test_two_pulls_are_compared_price_by_price() -> None:
    first = pd.DataFrame([_row(), _row(player="Mason Mount")])
    second = pd.DataFrame([_row(), _row(player="Mason Mount", bet365=1.25)])

    differing = schema.compare(first, second)

    assert list(differing["player"]) == ["Mason Mount"]
    assert schema.compare(first, first).empty
