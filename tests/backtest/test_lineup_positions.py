"""Formation slots turned into the position groups the pricing uses."""

import numpy as np
import pandas as pd
import pytest

from backtest.lineup_positions import COARSE, LINEUP, USUAL, assign_groups, formation_groups

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("formation", "expected"),
    [
        ("4-2-3-1", ("FB", "CB", "CB", "FB", "CM", "CM", "W", "AM", "W", "ST")),
        ("4-3-3", ("FB", "CB", "CB", "FB", "CM", "CM", "CM", "W", "ST", "W")),
        ("3-4-2-1", ("CB", "CB", "CB", "FB", "CM", "CM", "FB", "AM", "AM", "ST")),
        ("3-5-2", ("CB", "CB", "CB", "FB", "CM", "CM", "CM", "FB", "ST", "ST")),
        ("4-4-2", ("FB", "CB", "CB", "FB", "W", "CM", "CM", "W", "ST", "ST")),
        ("4-1-4-1", ("FB", "CB", "CB", "FB", "CM", "W", "CM", "CM", "W", "ST")),
        ("5-4-1", ("FB", "CB", "CB", "CB", "FB", "W", "CM", "CM", "W", "ST")),
        ("3-4-1-2", ("CB", "CB", "CB", "FB", "CM", "CM", "FB", "AM", "ST", "ST")),
    ],
)
def test_formations_map_to_groups_in_lineup_order(formation, expected) -> None:
    assert formation_groups(formation) == expected


@pytest.mark.parametrize("formation", ["4-4", "4-4-3", "abc", "4-0-3-3"])
def test_formations_that_do_not_make_ten_are_refused(formation) -> None:
    with pytest.raises(ValueError, match="formation"):
        formation_groups(formation)


def _row(player, started, formation, slot, coarse="M"):
    return {
        "player": player,
        "started": started,
        "formation": formation,
        "slot": slot,
        "coarse": coarse,
    }


def test_group_comes_from_lineup_then_earlier_lineups_then_coarse() -> None:
    # Arrange: player 7 starts as a winger, then comes off the bench; player 9 has no lineup
    players = pd.DataFrame(
        [
            _row(7, True, "4-2-3-1", 7),
            _row(7, False, "4-2-3-1", 14),
            _row(9, True, np.nan, np.nan, coarse="F"),
            _row(1, True, "4-2-3-1", 0, coarse="G"),
        ]
    )

    # Act
    out = assign_groups(players)

    # Assert
    assert list(out["group"]) == ["W", "W", "ST", "GK"]
    assert list(out["group_source"]) == [LINEUP, USUAL, COARSE, LINEUP]


def test_usual_group_never_uses_the_match_itself() -> None:
    players = pd.DataFrame([_row(7, False, np.nan, np.nan), _row(7, True, "4-3-3", 5)])

    out = assign_groups(players)

    assert out.loc[0, "group_source"] == COARSE
