"""Team props across divisions: inputs come from earlier matches only."""

import numpy as np
import pandas as pd
import pytest

from backtest import team_walk
from fairprice import constants as shipped
from measurement.data import TEAM_STATS

pytestmark = pytest.mark.unit


def _table(matches_per_team: int = 14) -> pd.DataFrame:
    rng = np.random.default_rng(9)
    teams = ["A", "B", "C", "D"]
    rows, match = [], 0
    for season in (2024, 2025):
        for round_ in range(matches_per_team):
            for home, away in (
                ((teams[0], teams[1]), (teams[2], teams[3]))
                if round_ % 2
                else ((teams[1], teams[2]), (teams[3], teams[0]))
            ):
                date = pd.Timestamp(f"{season}-08-01") + pd.Timedelta(days=7 * round_)
                counts = {
                    stat: (float(rng.poisson(10)), float(rng.poisson(8))) for stat in TEAM_STATS
                }
                for is_home, team, opp in ((1, home, away), (0, away, home)):
                    row = {
                        "lg": "E2",
                        "season": season,
                        "date": date,
                        "mid": match,
                        "team": team,
                        "opp": opp,
                        "home": is_home,
                    }
                    for stat, (made_home, made_away) in counts.items():
                        row[stat] = made_home if is_home else made_away
                        row[f"{stat}_ag"] = made_away if is_home else made_home
                    row["sup"] = 0.2 if is_home else -0.2
                    row["pover"] = 0.5
                    rows.append(row)
                match += 1
    return pd.DataFrame(rows)


def test_every_division_has_a_tier_and_unknown_ones_are_refused() -> None:
    assert team_walk.tier_of("E0") == "Top five leagues"
    assert team_walk.tier_of("SC2") == "Scottish lower divisions"
    with pytest.raises(ValueError, match="no tier"):
        team_walk.tier_of("XX")


def test_last_twenty_average_excludes_the_match_itself() -> None:
    table = _table()

    frame = team_walk.prepare(table)

    team = frame[frame["team"] == "A"].reset_index(drop=True)
    assert np.isnan(team.loc[0, "shots_made"]) and team.loc[0, "n"] == 0
    assert team.loc[3, "shots_made"] == pytest.approx(team.loc[:2, "shots"].mean())
    assert team.loc[3, "opp_n"] >= 1


def test_league_average_uses_last_season_until_enough_matches() -> None:
    table = _table()

    frame = team_walk.prepare(table)

    second = frame[frame["season"] == 2025]
    last_season = table[table["season"] == 2024]["shots"].mean()
    assert second.iloc[0]["shots_avg"] == pytest.approx(last_season)
    assert frame[frame["season"] == 2024].iloc[0][["shots_avg"]].isna().all()


def test_league_average_ignores_the_match_itself_and_others_on_the_same_day() -> None:
    # Arrange: change one side's count in a late match of the second season
    table = _table(matches_per_team=30)
    target = table[(table["season"] == 2025)]["mid"].max()
    same_day = table.loc[table["mid"] == target, "date"].iloc[0]
    changed = table.assign(
        shots=table["shots"].where(~((table["mid"] == target) & (table["home"] == 0)), 500.0)
    )

    # Act
    before = team_walk.prepare(table)
    after = team_walk.prepare(changed)

    # Assert: nothing played that day sees the change
    that_day = before["date"] == same_day
    assert that_day.sum() == 4
    assert (before.loc[that_day, "shots_avg"] == after.loc[that_day, "shots_avg"]).all()


def test_run_prices_every_model_and_scores_against_the_count() -> None:
    out = team_walk.run(_table(), shipped.load(), first_season=2025)

    assert set(out["model"]) == {"new", "new_no_odds", "v4", "league"}
    assert set(out["stat"]) == set(team_walk.TEAM_LINES)
    assert out["p"].between(0, 1).all() and set(out["hit"]) <= {0, 1}
    assert (out["tier"] == "English League One, Two and National").all()
    assert (out["season"] >= 2025).all()
