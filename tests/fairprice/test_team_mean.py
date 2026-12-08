"""Tests for the team mean: venue, strength ratios, shrinkage and the match-odds term."""

import dataclasses

import pytest

from fairprice.devig import MatchOdds, match_odds, multiplicative, one_sided, overround
from fairprice.rates import recency_weights, shrink_rate, shrink_ratio
from fairprice.team_mean import (
    TeamMatch,
    TeamStatConstants,
    TeamSummary,
    raw_ratio,
    strength_ratio,
    team_mean,
)

LEAGUE_AVG = 12.5
EVEN_ODDS = MatchOdds(p_win=0.37, p_draw=0.26, p_lose=0.37, p_over25=0.5)


def matches(made: float, conceded: float, n: int) -> list[TeamMatch]:
    return [TeamMatch(made, conceded, at_home=(i % 2 == 0)) for i in range(n)]


@pytest.mark.unit
def test_no_history_gives_league_average_times_venue(team_shots: TeamStatConstants) -> None:
    result = team_mean(LEAGUE_AVG, True, [], [], team_shots)

    assert result.mean == pytest.approx(LEAGUE_AVG * 1.10)
    assert result.used_odds is False


@pytest.mark.unit
def test_strong_attack_is_shrunk_toward_the_league(team_shots: TeamStatConstants) -> None:
    few = strength_ratio(matches(18.75, 12.5, 3), LEAGUE_AVG, team_shots, side="made")
    many = strength_ratio(matches(18.75, 12.5, 40), LEAGUE_AVG, team_shots, side="made")

    assert 1.0 < few < many < 1.5


@pytest.mark.unit
def test_opponent_that_concedes_more_raises_the_mean(team_shots: TeamStatConstants) -> None:
    leaky = team_mean(LEAGUE_AVG, True, [], matches(12.5, 17.0, 20), team_shots)
    tight = team_mean(LEAGUE_AVG, True, [], matches(12.5, 9.0, 20), team_shots)

    assert leaky.mean > LEAGUE_AVG * 1.10 > tight.mean


@pytest.mark.unit
def test_recent_matches_count_for_more(team_shots: TeamStatConstants) -> None:
    improving = [TeamMatch(18.0, 12.5, True)] * 10 + [TeamMatch(8.0, 12.5, True)] * 10
    declining = list(reversed(improving))

    assert strength_ratio(improving, LEAGUE_AVG, team_shots, side="made") > strength_ratio(
        declining, LEAGUE_AVG, team_shots, side="made"
    )


@pytest.mark.unit
def test_favourite_gets_more_than_underdog_when_coefficient_is_positive(
    team_shots: TeamStatConstants,
) -> None:
    favourite = MatchOdds(0.75, 0.15, 0.10, 0.52)
    underdog = MatchOdds(0.10, 0.15, 0.75, 0.52)

    fav = team_mean(LEAGUE_AVG, True, [], [], team_shots, favourite)
    dog = team_mean(LEAGUE_AVG, True, [], [], team_shots, underdog)

    assert fav.used_odds and fav.mean > dog.mean


@pytest.mark.unit
def test_negative_total_coefficient_lowers_the_mean_in_open_games(
    team_shots: TeamStatConstants,
) -> None:
    cards_like = dataclasses.replace(team_shots, odds_sup=-0.2, odds_total=-0.5)
    open_game = dataclasses.replace(EVEN_ODDS, p_over25=0.70)

    assert (
        team_mean(LEAGUE_AVG, True, [], [], cards_like, open_game).mean
        < team_mean(LEAGUE_AVG, True, [], [], cards_like, EVEN_ODDS).mean
    )


@pytest.mark.unit
def test_match_factor_is_mean_over_the_teams_usual_level(team_shots: TeamStatConstants) -> None:
    result = team_mean(LEAGUE_AVG, False, matches(15.0, 12.5, 30), [], team_shots)

    assert result.match_factor == pytest.approx(result.mean / (LEAGUE_AVG * result.ratio_for))
    assert result.match_factor == pytest.approx(0.90)


@pytest.mark.unit
@pytest.mark.parametrize("bad_avg", [0.0, -1.0, float("nan")])
def test_rejects_bad_league_average(team_shots: TeamStatConstants, bad_avg: float) -> None:
    with pytest.raises(ValueError):
        team_mean(bad_avg, True, matches(10, 10, 2), [], team_shots)


@pytest.mark.unit
def test_rejects_negative_counts_and_unknown_side(team_shots: TeamStatConstants) -> None:
    with pytest.raises(ValueError):
        strength_ratio([TeamMatch(-1.0, 3.0, True)], LEAGUE_AVG, team_shots, side="made")
    with pytest.raises(ValueError):
        strength_ratio(matches(10, 10, 2), LEAGUE_AVG, team_shots, side="sideways")


@pytest.mark.unit
def test_recency_weights_halve_at_the_half_life() -> None:
    weights = recency_weights(11, 10.0)

    assert weights[0] == pytest.approx(1.0)
    assert weights[10] == pytest.approx(0.5)
    with pytest.raises(ValueError):
        recency_weights(3, 0.0)
    with pytest.raises(ValueError):
        recency_weights(-1, 5.0)


@pytest.mark.unit
def test_shrink_keeps_half_the_distance_at_k() -> None:
    assert shrink_ratio(1.4, 10.0, 10.0) == pytest.approx(1.2)
    assert shrink_ratio(1.4, 0.0, 10.0) == pytest.approx(1.0)
    assert shrink_rate(3.0, 8.0, 1.0, 8.0) == pytest.approx(2.0)
    assert shrink_rate(3.0, 0.0, 1.0, 0.0) == pytest.approx(1.0)
    with pytest.raises(ValueError):
        shrink_ratio(1.2, -1.0, 5.0)
    with pytest.raises(ValueError):
        shrink_rate(-1.0, 1.0, 1.0, 1.0)


@pytest.mark.unit
def test_two_way_fair_chances_sum_to_one() -> None:
    over, under = multiplicative([1.80, 2.00])

    assert over + under == pytest.approx(1.0)
    assert over > under
    assert overround([1.80, 2.00]) == pytest.approx(1 / 1.8 + 0.5 - 1)


@pytest.mark.unit
def test_one_sided_price_uses_the_stated_margin() -> None:
    assert one_sided(2.0, 0.07) == pytest.approx(0.5 / 1.07)
    with pytest.raises(ValueError):
        one_sided(2.0, -0.01)
    with pytest.raises(ValueError):
        one_sided(1.0, 0.07)
    with pytest.raises(ValueError):
        multiplicative([2.0])


@pytest.mark.unit
def test_match_odds_flip_for_the_away_side() -> None:
    home = match_odds(1.56, 4.82, 5.42, 1.47, 3.0, for_home=True)
    away = match_odds(1.56, 4.82, 5.42, 1.47, 3.0, for_home=False)

    assert home.supremacy == pytest.approx(-away.supremacy)
    assert home.p_over25 == away.p_over25 > 0.5
    assert home.p_win + home.p_draw + home.p_lose == pytest.approx(1.0)


@pytest.mark.unit
def test_summary_matches_rows_with_the_same_averages(team_shots: TeamStatConstants) -> None:
    rows = matches(16.0, 10.0, 20)
    summary = TeamSummary(16.0, 10.0, matches=20, home_matches=10)

    from_rows, _ = raw_ratio(rows, LEAGUE_AVG, team_shots, side="made")
    from_summary, sample = raw_ratio(summary, LEAGUE_AVG, team_shots, side="made")

    assert from_summary == pytest.approx(from_rows, rel=0.01)
    assert sample == 20.0


@pytest.mark.unit
def test_summary_of_mostly_home_games_is_marked_down(team_shots: TeamStatConstants) -> None:
    mostly_home = TeamSummary(16.0, 10.0, matches=20, home_matches=16)
    mostly_away = TeamSummary(16.0, 10.0, matches=20, home_matches=4)

    home_ratio, _ = raw_ratio(mostly_home, LEAGUE_AVG, team_shots, side="made")
    away_ratio, _ = raw_ratio(mostly_away, LEAGUE_AVG, team_shots, side="made")

    assert home_ratio < away_ratio


@pytest.mark.unit
def test_empty_summary_gives_no_adjustment(team_shots: TeamStatConstants) -> None:
    assert raw_ratio(TeamSummary(0.0, 0.0, 0, 0), LEAGUE_AVG, team_shots, side="conceded") == (
        1.0,
        0.0,
    )


@pytest.mark.unit
@pytest.mark.parametrize(
    ("made", "conceded", "played", "home"),
    [(-1.0, 10.0, 20, 10), (12.0, float("nan"), 20, 10), (12.0, 10.0, 20, 21), (12.0, 10.0, -1, 0)],
)
def test_bad_summary_is_refused(made: float, conceded: float, played: int, home: int) -> None:
    with pytest.raises(ValueError):
        TeamSummary(made, conceded, played, home)
