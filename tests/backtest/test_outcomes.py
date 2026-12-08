"""Own counts and carry-over counts, with the replacement found from minutes played."""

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


def test_pairing_ignores_entry_and_exit_minutes_that_are_wrong() -> None:
    # 2025/26 style rows: every entry and exit minute reads 0 and the minutes sum to 89
    players = pd.DataFrame(
        [
            _row(1, True, 61, 0, 0, shots=1, coarse="D"),
            _row(2, True, 75, 0, 0, shots=0, coarse="F"),
            _row(3, False, 14, 0, 0, shots=5, coarse="D"),
            _row(4, False, 28, 0, 0, shots=2, coarse="F"),
        ]
    )

    out = with_carry_over(players)

    assert list(out["shots_carry"][:2]) == [3.0, 5.0]


def test_a_role_match_is_made_before_any_other_starter_takes_the_substitute() -> None:
    # Both starters left together; the forward must not lose the forward who came on
    players = pd.DataFrame(
        [
            _row(1, True, 70, 0, 70, shots=0, coarse="M"),
            _row(2, True, 70, 0, 70, shots=0, coarse="F"),
            _row(3, False, 20, 70, 90, shots=4, coarse="F"),
            _row(4, False, 20, 70, 90, shots=1, coarse="D"),
        ]
    )

    out = with_carry_over(players)

    assert list(out["shots_carry"][:2]) == [1.0, 4.0]


def test_a_starter_sent_off_with_nobody_coming_on_keeps_his_own_count() -> None:
    players = pd.DataFrame([_row(1, True, 40, 0, 40, shots=2), _row(2, False, 10, 80, 90, shots=3)])

    out = with_carry_over(players)

    assert out["shots_carry"][0] == 2.0


def test_a_missing_count_stays_missing_in_the_carry_over() -> None:
    players = pd.DataFrame(
        [
            _row(1, True, 60, 0, 60, shots=2, carded=np.nan),
            _row(2, False, 30, 60, 90, shots=3, carded=1.0),
        ]
    )

    out = with_carry_over(players)

    assert out["shots_carry"][0] == 5.0
    assert np.isnan(out["carded_carry"][0])


def test_carry_over_is_missing_for_a_player_who_did_not_play() -> None:
    players = pd.DataFrame([_row(1, True, 0, np.nan, np.nan, shots=0)])

    out = with_carry_over(players)

    assert np.isnan(out["shots_carry"][0])
