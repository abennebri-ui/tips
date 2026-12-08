"""Own counts and carry-over counts from entry and exit minutes."""

import numpy as np
import pandas as pd
import pytest

from backtest.outcomes import with_carry_over

pytestmark = pytest.mark.unit


def _row(player, started, minutes, start, finish, shots, coarse="M", carded=0.0):
    return {
        "match_id": "m1",
        "side": "home",
        "player": player,
        "started": started,
        "minutes": minutes,
        "start_min": start,
        "finish_min": finish,
        "coarse": coarse,
        "shots": shots,
        "sot": 0.0,
        "tackles": 0.0,
        "fouls": 0.0,
        "fouls_won": 0.0,
        "carded": carded,
    }


def test_replacement_count_is_added_to_the_starter_who_went_off() -> None:
    # Arrange: player 1 goes off at 60 for player 3; player 2 plays the full match
    players = pd.DataFrame(
        [
            _row(1, True, 60, 0, 60, shots=2),
            _row(2, True, 90, 0, 90, shots=1),
            _row(3, False, 30, 60, 90, shots=3),
        ]
    )

    # Act
    out = with_carry_over(players)

    # Assert
    assert list(out["shots_carry"][:2]) == [5.0, 1.0]
    assert np.isnan(out["shots_carry"][2])


def test_same_minute_substitutes_are_paired_by_role_and_cards_cap_at_one() -> None:
    players = pd.DataFrame(
        [
            _row(1, True, 70, 0, 70, shots=0, coarse="D", carded=1.0),
            _row(2, True, 70, 0, 70, shots=0, coarse="F"),
            _row(3, False, 20, 70, 90, shots=4, coarse="F"),
            _row(4, False, 20, 70, 90, shots=1, coarse="D", carded=1.0),
        ]
    )

    out = with_carry_over(players)

    assert list(out["shots_carry"][:2]) == [1.0, 4.0]
    assert out["carded_carry"][0] == 1.0


def test_carry_over_is_missing_without_entry_minutes() -> None:
    players = pd.DataFrame([_row(1, True, 90, np.nan, np.nan, shots=2)])

    out = with_carry_over(players)

    assert np.isnan(out["shots_carry"][0])
