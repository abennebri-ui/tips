"""Old against new on one match request: the same inputs through v4 and the library.

Run:  python -m backtest.compare_v4 < request.json   (prints a Markdown table)
The request is the pricing command's own format with team histories given as
last-N averages.
"""

from __future__ import annotations

import json
import logging
import sys
from collections.abc import Mapping
from typing import Any

from backtest import v4_baseline as v4
from fairprice.constants import Constants, load
from fairprice.positions import position_group
from fairprice.price import price_match

LOG = logging.getLogger("backtest.compare_v4")
OWN_COUNT_RULE = "must_start"
HEADER = (
    "| Bet | v4 chance | v4 fair | New chance | New fair | Change (points) |\n"
    "|---|---|---|---|---|---|"
)


def _row(label: str, old: float, new: float) -> str:
    return (
        f"| {label} | {old:.1%} | {1 / old:.2f} | {new:.1%} | {1 / new:.2f} | "
        f"{(new - old) * 100:+.1f} |"
    )


def _v4_team_means(request: Mapping[str, Any]) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {"home": {}, "away": {}}
    for side, other in (("home", "away"), ("away", "home")):
        team, opponent = request["teams"][side], request["teams"][other]
        for stat, league_avg in team["league_avg"].items():
            own, against = team["history"][stat], opponent["history"][stat]
            out[side][stat] = v4.team_mean(
                league_avg,
                side == "home",
                own["made_per_match"],
                against["conceded_per_match"],
                min(own["matches"], against["matches"]),
            )
    return out


def team_rows(request: Mapping[str, Any], reply: Mapping[str, Any]) -> list[str]:
    old_means = _v4_team_means(request)
    rows = []
    for side in ("home", "away"):
        name = request["teams"][side]["name"]
        for stat, block in reply["teams"][side].items():
            for line, price in block["lines"].items():
                old = v4.p_over(old_means[side][stat], float(line))
                rows.append(_row(f"{name} {stat} over {line}", old, price["p_over"]))
    return rows


def player_rows(
    request: Mapping[str, Any], reply: Mapping[str, Any], constants: Constants
) -> list[str]:
    old_team = _v4_team_means(request)
    rows = []
    for player, priced in zip(request["players"], reply["players"], strict=True):
        side = player["team"]
        usual = request["teams"][side]["history"]
        for stat, block in player["stats"].items():
            if stat not in v4.PLAYER_SHRINK_K:
                continue
            history = [(m, c) for m, c, started in block["history"] if started][:15]
            prior = constants.player[stat].position_per90[position_group(player["position"])]
            driver = constants.drivers.get(stat)
            factor = 1.0
            if driver is not None and driver.view == "own":
                factor = (
                    old_team[side][driver.team_stat] / usual[driver.team_stat]["made_per_match"]
                )
            mean = v4.player_mean(
                v4.player_rate(stat, history, prior), v4.expected_minutes(history), factor
            )
            for line, price in priced["stats"][stat]["prices"][OWN_COUNT_RULE].items():
                label = f"{player['name']} {stat} over {line}"
                rows.append(_row(label, v4.p_over(mean, float(line)), price["p_over"]))
    return rows


def compare(request: dict[str, Any]) -> str:
    """Markdown table of v4 against the library, own-count rule for players."""
    own_count = json.loads(json.dumps(request))
    for player in own_count["players"]:
        player["status"] = "starter"
        player["rules"] = {
            book: dict.fromkeys(player["stats"], OWN_COUNT_RULE)
            for book in ("Bet365", "Sky Bet", "Paddy Power")
        }
    constants = load()
    reply = price_match(own_count, constants)
    rows = team_rows(own_count, reply) + player_rows(own_count, reply, constants)
    return "\n".join([HEADER, *rows])


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    LOG.info(compare(json.load(sys.stdin)))


if __name__ == "__main__":
    main()
