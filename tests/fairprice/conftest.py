"""Hand-built constants for unit tests, so tests do not depend on measured values."""

import pytest

from fairprice.minutes import BenchMinutes, MinutesConstants, PositionMinutes
from fairprice.player_mean import PlayerStatConstants
from fairprice.team_mean import TeamStatConstants


@pytest.fixture
def team_shots() -> TeamStatConstants:
    return TeamStatConstants(
        venue_home=1.10,
        venue_away=0.90,
        shrink_k_for=7.0,
        shrink_k_against=7.0,
        half_life=15.0,
        dispersion=1.6,
        odds_c=0.0,
        odds_w=0.85,
        odds_sup=0.5,
        odds_total=0.5,
    )


@pytest.fixture
def player_shots() -> PlayerStatConstants:
    return PlayerStatConstants(
        shrink_k=8.0,
        half_life=15.0,
        dispersion=1.1,
        position_per90={
            "ST": 2.8,
            "W": 2.2,
            "AM": 2.0,
            "CM": 1.0,
            "FB": 0.6,
            "CB": 0.5,
            "GK": 0.02,
        },
        replacement_per90={
            "ST": 3.4,
            "W": 2.8,
            "AM": 2.4,
            "CM": 1.3,
            "FB": 0.8,
            "CB": 0.6,
            "GK": 0.02,
        },
        sub_multiplier={"ST": 1.3, "W": 1.3, "AM": 1.3, "CM": 1.3, "FB": 1.3, "CB": 1.3, "GK": 1.0},
        prior_shrink_k=10.0,
        penalty_taker_add=0.12,
        security="less_secure",
    )


@pytest.fixture
def minutes_constants() -> MinutesConstants:
    exit_minutes = (45.0, 60.0, 70.0, 80.0, 88.0)
    return MinutesConstants(
        starter={
            "ST": PositionMinutes(0.35, exit_minutes, (0.07, 0.11, 0.28, 0.30, 0.24)),
            "CB": PositionMinutes(0.85, exit_minutes, (0.30, 0.15, 0.20, 0.20, 0.15)),
        },
        bench={
            "ST": BenchMinutes(0.55, (10.0, 20.0, 30.0, 45.0), (0.30, 0.35, 0.25, 0.10)),
            "CB": BenchMinutes(0.20, (10.0, 20.0, 30.0, 45.0), (0.40, 0.25, 0.15, 0.20)),
        },
        finish_shrink_k=20.0,
    )
