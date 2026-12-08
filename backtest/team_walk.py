"""Team props scored across every division with match stats, by league tier.

Each team-match in the test seasons is priced from what a live scan would
hold: both sides' flat averages over their last 20 league matches, the league
average for the season so far, and the match odds. Only six divisions were
used to measure the constants; the rest have never been seen by them.

Run:  python -m backtest.team_walk --constants PATH --out backtest/results/teams.pkl
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import pandas as pd

from backtest import v4_baseline as v4
from fairprice import constants as shipped
from fairprice.constants import Constants
from fairprice.counts import p_over, pmf
from fairprice.devig import MatchOdds
from fairprice.team_mean import TeamSummary, team_mean
from measurement.data import TEAM_STATS, load_team_matches

LOG = logging.getLogger("backtest.team_walk")

TIERS = {
    "Top five leagues": ("E0", "D1", "I1", "SP1", "F1"),
    "Championship": ("E1",),
    "Other second tiers": ("D2", "I2", "SP2", "F2"),
    "English League One, Two and National": ("E2", "E3", "EC"),
    "Other top divisions": ("SC0", "N1", "P1", "B1", "T1", "G1"),
    "Scottish lower divisions": ("SC1", "SC2", "SC3"),
}
TEAM_LINES: dict[str, tuple[float, ...]] = {
    "shots": (8.5, 10.5, 12.5, 14.5, 16.5),
    "sot": (2.5, 3.5, 4.5, 5.5),
    "corners": (3.5, 4.5, 5.5, 6.5),
    "fouls": (9.5, 10.5, 11.5, 12.5, 13.5),
    "yellows": (0.5, 1.5, 2.5, 3.5),
}
LAST_MATCHES = 20
MIN_HISTORY = 5
MIN_SEASON_ROWS = 40
FIRST_TEST_SEASON = 2025
HISTORY_FROM_SEASON = 2023


def tier_of(division: str) -> str:
    for tier, divisions in TIERS.items():
        if division in divisions:
            return tier
    raise ValueError(f"division {division!r} has no tier on record")


def _last_n(table: pd.DataFrame, column: str) -> pd.Series:
    """Mean of the team's previous matches in the division, up to the last 20."""
    grouped = table.groupby(["lg", "team"], sort=False)[column]
    return grouped.transform(lambda s: s.shift(1).rolling(LAST_MATCHES, min_periods=1).mean())


def _league_average(table: pd.DataFrame, stat: str) -> pd.Series:
    """League average over earlier days of the season, or last season's early on.

    Counted by day, so neither the match itself nor another match on the same
    day is in its own average.
    """
    keys = ["lg", "season"]
    daily = table.groupby([*keys, "date"], sort=True)[stat].agg(["sum", "count"])
    earlier = (daily.groupby(level=keys).cumsum() - daily).reset_index()
    seen = table[[*keys, "date"]].merge(earlier, on=[*keys, "date"], how="left")
    seen = seen.set_axis(table.index)
    rows = seen["count"]
    current = (seen["sum"] / rows.where(rows > 0)).where(rows >= MIN_SEASON_ROWS)
    season_mean = table.groupby(keys)[stat].mean().rename("last").reset_index()
    season_mean["season"] += 1
    last = table[keys].merge(season_mean, on=keys, how="left")["last"]
    return current.fillna(last.set_axis(table.index))


def prepare(table: pd.DataFrame) -> pd.DataFrame:
    """Attach, per stat, each side's last-20 averages and the league average."""
    out = table.sort_values(["date", "mid", "home"]).reset_index(drop=True)
    out["n"] = out.groupby(["lg", "team"], sort=False).cumcount().clip(upper=LAST_MATCHES)
    out["n_home"] = _last_n(out, "home") * out["n"]
    for stat in TEAM_STATS:
        out[f"{stat}_made"] = _last_n(out, stat)
        out[f"{stat}_lost"] = _last_n(out, f"{stat}_ag")
        out[f"{stat}_avg"] = _league_average(out, stat)
    opponent = out[["mid", "team", "n", "n_home", *[f"{s}_lost" for s in TEAM_STATS]]]
    opponent = opponent.rename(columns={c: f"opp_{c}" for c in opponent.columns if c != "mid"})
    return out.merge(opponent, left_on=["mid", "opp"], right_on=["mid", "opp_team"], how="left")


def _odds(row: pd.Series) -> MatchOdds | None:
    """Only supremacy and the over 2.5 chance are used; the split is a placeholder."""
    if pd.isna(row["sup"]) or pd.isna(row["pover"]):
        return None
    sup = float(row["sup"])
    return MatchOdds(max(sup, 0.0), 1.0 - abs(sup), max(-sup, 0.0), float(row["pover"]))


def price_row(row: pd.Series, stat: str, constants: Constants) -> dict[str, tuple[float, float]]:
    """Mean and dispersion for each model for one team in one match."""
    stat_constants = constants.team[stat]
    league_avg = float(row[f"{stat}_avg"])
    own = TeamSummary(float(row[f"{stat}_made"]), 0.0, int(row["n"]), int(round(row["n_home"])))
    other = TeamSummary(
        0.0, float(row[f"opp_{stat}_lost"]), int(row["opp_n"]), int(round(row["opp_n_home"]))
    )
    at_home = bool(row["home"])
    new = team_mean(league_avg, at_home, own, other, stat_constants, _odds(row))
    old = v4.team_mean(
        league_avg, at_home, own.made_per_match, other.conceded_per_match, min(own.matches, 20)
    )
    dispersion = stat_constants.dispersion
    return {
        "new": (new.mean, dispersion),
        "new_no_odds": (new.base, dispersion),
        "v4": (old, v4.DISPERSION),
        "league": (league_avg * stat_constants.venue(at_home), dispersion),
    }


def run(
    table: pd.DataFrame, constants: Constants, first_season: int = FIRST_TEST_SEASON
) -> pd.DataFrame:
    frame = prepare(table)
    usable = (
        (frame["season"] >= first_season)
        & (frame["n"] >= MIN_HISTORY)
        & (frame["opp_n"] >= MIN_HISTORY)
        & frame["sup"].notna()
        & frame["pover"].notna()
    )
    rows = []
    for _, row in frame[usable].iterrows():
        for stat, lines in TEAM_LINES.items():
            if pd.isna(row[f"{stat}_avg"]) or row[f"{stat}_avg"] <= 0:
                continue
            for model, (mean, dispersion) in price_row(row, stat, constants).items():
                dist = None if model == "v4" else pmf(mean, dispersion)
                for line in lines:
                    chance = v4.p_over(mean, line) if dist is None else p_over(dist, line)
                    rows.append(
                        (
                            row["lg"],
                            row["season"],
                            row["mid"],
                            stat,
                            line,
                            model,
                            chance,
                            int(row[stat] > line),
                        )
                    )
    out = pd.DataFrame(
        rows, columns=["lg", "season", "match_id", "stat", "line", "model", "p", "hit"]
    )
    return out.assign(tier=out["lg"].map(tier_of))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--constants", type=Path, default=shipped.DEFAULT_PATH)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    divisions = tuple(d for group in TIERS.values() for d in group)
    table = load_team_matches(divisions=divisions, min_season=HISTORY_FROM_SEASON)
    out = run(table, shipped.load(args.constants))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    out.to_pickle(args.out)
    LOG.info("wrote %s rows for %s matches to %s", len(out), out["match_id"].nunique(), args.out)


if __name__ == "__main__":
    main()
