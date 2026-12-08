"""Tests for the minutes distribution."""

import pytest

from fairprice.counts import p_over, pmf
from fairprice.minutes import (
    MinutesConstants,
    MinutesDist,
    bench_minutes,
    certain,
    starter_minutes,
)
from fairprice.settlement import must_start


@pytest.mark.unit
def test_position_table_is_used_when_the_player_has_no_record(
    minutes_constants: MinutesConstants,
) -> None:
    dist = starter_minutes("ST", minutes_constants)

    assert dist.p_full == pytest.approx(0.35)
    assert sum(dist.probs) == pytest.approx(1.0)
    assert 70 < dist.mean < 85


@pytest.mark.unit
def test_own_record_moves_the_finish_chance_part_of_the_way(
    minutes_constants: MinutesConstants,
) -> None:
    ever_present = starter_minutes("ST", minutes_constants, own_starts=20, own_full_matches=20)

    assert 0.35 < ever_present.p_full < 1.0
    assert ever_present.p_full == pytest.approx((20 + 20 * 0.35) / 40)


@pytest.mark.unit
def test_distribution_gives_a_lower_one_plus_chance_than_average_minutes(
    minutes_constants: MinutesConstants,
) -> None:
    dist = starter_minutes("ST", minutes_constants)
    with_distribution = p_over(must_start(3.0, dist, 1.0), 0.5)
    with_average = p_over(pmf(3.0 * dist.mean / 90.0, 1.0), 0.5)

    assert with_distribution < with_average
    assert with_average - with_distribution < 0.03


@pytest.mark.unit
def test_bench_player_has_a_chance_of_not_appearing(minutes_constants: MinutesConstants) -> None:
    p_appear, dist = bench_minutes("ST", minutes_constants)

    assert p_appear == pytest.approx(0.55)
    assert dist.mean < 45


@pytest.mark.unit
def test_rejects_bad_inputs(minutes_constants: MinutesConstants) -> None:
    with pytest.raises(ValueError):
        starter_minutes("LIBERO", minutes_constants)
    with pytest.raises(ValueError):
        bench_minutes("LIBERO", minutes_constants)
    with pytest.raises(ValueError):
        starter_minutes("ST", minutes_constants, own_starts=3, own_full_matches=5)
    with pytest.raises(ValueError):
        MinutesDist((90.0, 60.0), (0.5, 0.4))
    with pytest.raises(ValueError):
        MinutesDist((120.0,), (1.0,))
    with pytest.raises(ValueError):
        MinutesDist((), ())
    assert certain(90.0).p_full == 1.0
