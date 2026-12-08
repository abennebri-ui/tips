"""Price every past Premier League match as a live scan would have, then record what happened.

For each match the request is built from earlier matches only (backtest.inputs),
sent through the same pricing code the skill runs, and each priced line is
stored beside its outcome. Three versions of the new pricing are stored (full,
without match odds, without any match factor) with two reference models: the
rules v4 arithmetic and the position average.

Run:  python -m backtest.walkforward --constants PATH --out backtest/results/players.pkl
"""

from __future__ import annotations

import argparse
import copy
import logging
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

import pandas as pd

from backtest import v4_baseline as v4
from backtest.data import football_data, fpl
from backtest.inputs import CARD, CARRY, OWN, build_request, team_rows
from backtest.lineup_positions import assign_groups
from backtest.outcomes import with_carry_over
from fairprice import constants as shipped
from fairprice.constants import Constants
from fairprice.counts import p_over, pmf
from fairprice.minutes import starter_minutes
from fairprice.price import price_match

LOG = logging.getLogger("backtest.walkforward")

FIRST_TEST_SEASON = 2026
V4_STARTS = 15
Request = dict[str, Any]
Row = dict[str, Any]


def _without_odds(request: Request) -> Request:
    return {key: value for key, value in request.items() if key != "odds"}


def _without_factor(request: Request) -> Request:
    out = copy.deepcopy(request)
    for team in out["teams"].values():
        team["league_avg"], team["history"] = {}, {}
    return out


VARIANTS: dict[str, Callable[[Request], Request]] = {
    "new": lambda request: request,
    "new_no_odds": _without_odds,
    "new_no_factor": _without_factor,
}


def _priced_lines(reply: Mapping[str, Any], model: str) -> Iterator[Row]:
    for player in reply["players"]:
        for stat, block in player["stats"].items():
            for kind in (OWN, CARRY):
                if kind == CARRY and player["status"] != "starter":
                    continue
                prices = block["prices"][block["by_bookmaker"][kind]["rule"]]
                for line, price in prices.items():
                    yield {
                        "player": int(player["name"]),
                        "stat": stat,
                        "kind": kind,
                        "line": float(line),
                        "model": model,
                        "p": price["p_over"],
                    }


def _v4_team_factor(request: Request, side: str, stat: str, constants: Constants) -> float:
    """v4's team mean over the team's usual, for stats driven by the player's own team."""
    driver = constants.drivers.get(stat)
    if driver is None or driver.view != "own":
        return 1.0
    team = request["teams"][side]
    other = request["teams"]["away" if side == "home" else "home"]
    own, against = team["history"].get(driver.team_stat), other["history"].get(driver.team_stat)
    if not own or not against or own["made_per_match"] <= 0:
        return 1.0
    mean = v4.team_mean(
        team["league_avg"][driver.team_stat],
        side == "home",
        own["made_per_match"],
        against["conceded_per_match"],
        min(own["matches"], against["matches"]),
    )
    return float(mean / own["made_per_match"])


def _reference_lines(request: Request, constants: Constants) -> Iterator[Row]:
    """The v4 arithmetic and the position average, starters' own counts only."""
    for player in request["players"]:
        if player["status"] != "starter":
            continue
        group = player["position"]
        minutes = starter_minutes(group, constants.minutes, 0, 0).mean
        for stat, block in player["stats"].items():
            if stat == CARD:
                continue
            base = {"player": int(player["name"]), "stat": stat, "kind": OWN}
            prior = constants.player[stat].position_per90[group]
            average = pmf(prior * minutes / v4.FULL_MATCH, 1.0)
            starts = [(m, c) for m, c, started in block["history"] if started][:V4_STARTS]
            old_mean = None
            if starts:
                factor = _v4_team_factor(request, player["team"], stat, constants)
                rate = v4.player_rate(stat, starts, prior)
                old_mean = v4.player_mean(rate, v4.expected_minutes(starts), factor)
            for line in block["lines"]:
                yield {**base, "line": line, "model": "position", "p": p_over(average, line)}
                if old_mean is not None:
                    yield {**base, "line": line, "model": "v4", "p": v4.p_over(old_mean, line)}


def price_one(request: Request, constants: Constants) -> list[Row]:
    rows = list(_reference_lines(request, constants))
    for model, change in VARIANTS.items():
        rows.extend(_priced_lines(price_match(change(request), constants), model))
    return rows


def _outcomes(squad: pd.DataFrame) -> pd.DataFrame:
    """Long table of what each player did: own count and carry-over count per stat."""
    parts = []
    for stat in (*fpl.STAT_COLUMNS, "carded"):
        name = CARD if stat == "carded" else stat
        for kind, column in ((OWN, stat), (CARRY, f"{stat}_carry")):
            part = squad[["match_id", "player", column]].rename(columns={column: "count"})
            parts.append(part.assign(stat=name, kind=kind))
    return pd.concat(parts, ignore_index=True)


def load_inputs(fpl_root: Path, results_folder: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Matches with odds and referee, and player rows with groups and carry-over counts."""
    fixtures, players = fpl.load_all(fpl_root)
    results = football_data.load_all(results_folder)
    matches = fixtures.merge(
        results.drop(columns=["date"]),
        on=["season", "home_code", "away_code"],
        how="inner",
        validate="one_to_one",
    )
    if len(matches) < len(fixtures):
        LOG.warning("%d matches left out: no odds and referee row", len(fixtures) - len(matches))
    return matches, with_carry_over(assign_groups(players))


def run(
    matches: pd.DataFrame,
    players: pd.DataFrame,
    constants: Constants,
    first_season: int = FIRST_TEST_SEASON,
    only: frozenset[str] | None = None,
) -> pd.DataFrame:
    """Every priced line for every test match (or just those in ``only``), with outcomes."""
    results = matches.sort_values("date")
    teams = team_rows(results)
    played = players[(players["minutes"] > 0) & players["side"].notna()]
    appearances = {int(code): rows for code, rows in played.groupby("player")}
    outfield = played[played["group"] != "GK"]
    squads = dict(iter(outfield.groupby("match_id")))
    priced = []
    for match in results[results["season"] >= first_season].itertuples(index=False):
        squad = squads.get(match.match_id)
        if squad is None or (only is not None and match.match_id not in only):
            continue
        request = build_request(match, squad, appearances, teams, results)
        rows = pd.DataFrame(price_one(request, constants)).assign(match_id=match.match_id)
        priced.append(rows)
    lines = pd.concat(priced, ignore_index=True)
    about = played[
        ["match_id", "player", "season", "date", "side", "group", "group_source", "started"]
    ]
    out = lines.merge(_outcomes(played), on=["match_id", "player", "stat", "kind"], how="left")
    out = out.merge(about, on=["match_id", "player"], how="left")
    counted = out.dropna(subset=["count"])
    if len(counted) < len(out):
        LOG.info("%d lines left out: the source has no count for them", len(out) - len(counted))
    return counted.assign(hit=(counted["count"] > counted["line"]).astype(int))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--constants", type=Path, default=shipped.DEFAULT_PATH)
    parser.add_argument("--fpl", type=Path, default=Path("data/fplci"))
    parser.add_argument("--results", type=Path, default=Path("data/football_data"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    matches, players = load_inputs(args.fpl, args.results)
    table = run(matches, players, shipped.load(args.constants))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    table.to_pickle(args.out)
    LOG.info(
        "wrote %s rows for %s matches to %s", len(table), table["match_id"].nunique(), args.out
    )


if __name__ == "__main__":
    main()
