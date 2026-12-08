"""Run every measurement and write the constants file the skill ships with.

Each block records where it came from, how much data stands behind it and a
security mark. Values that no data in hand could measure are written under
"assumptions" with the reason.

Run:  python -m measurement.export_constants [--max-team-season 2025]
          [--max-player-season 2026] [--generated 2026-12-08] [--out PATH]
          [--trust reports/backtest/trust.json]   (verdicts from the backtest, if run)
"""

from __future__ import annotations

import argparse
import json
import logging
from dataclasses import asdict
from pathlib import Path
from typing import Any

from fairprice import constants as shipped
from measurement import card_by_fouls, minutes_tables, odds_term, player_rates

LOG = logging.getLogger("measurement.export_constants")

DEFAULT_OUT = shipped.DEFAULT_PATH
DEFAULT_TRUST = Path("reports/backtest/trust.json")
TRUST_BLOCKS = ("pass_mark", "player", "team")
VERSION = "5.0-draft"
TEAM_SOURCE = "football-data.co.uk mirror (xgabora/Club-Football-Match-Data-2000-2025), six leagues"
PLAYER_SOURCE = "FBref match logs (JaseZiv/worldfootballR_data), top five leagues"
LESS_SECURE = ("shots", "sot", "tackles")  # one season and the start of the next
DRIVERS: dict[str, dict[str, str] | None] = {
    "shots": {"team_stat": "shots", "view": "own"},
    "sot": {"team_stat": "sot", "view": "own"},
    "fouls": {"team_stat": "fouls", "view": "own"},
    "fouls_won": {"team_stat": "fouls", "view": "opponent"},
    "tackles": None,
}
PENALTY_TAKER_ADD = {"shots": 0.12, "sot": 0.12}
REFEREE_SHRINK_K = 80.0
TOP_FIVE = ("premier_league", "la_liga", "serie_a", "bundesliga", "ligue_1")
SKY_HELP_PAGE = (
    "championship",
    "league_one",
    "league_two",
    "champions_league",
    "europa_league",
    "conference_league",
    "fa_cup",
    "efl_cup",
    "scottish_premiership",
)
ASSUMPTIONS: dict[str, dict[str, Any]] = {
    "one_sided_margin": {
        "value": 0.07,
        "basis": "carried over from rules v4; whether it rises with price is an open question",
    },
    "p_appear_if_benched": {
        "value": 0.5,
        "basis": "about 4.2 substitutions among 8 outfield bench players; the match logs "
        "do not list unused substitutes, so this is not measured",
    },
    "prior_shrink_k": {
        "value": "same as shrink_k",
        "basis": "weight of last season's rate against the position average; not yet measured",
    },
    "opponent_elasticity": {
        "value": 1.0,
        "basis": "research found 0.83 to 1.15 across six stats; 1 used until the backtest",
    },
    "penalty_taker_add": {
        "value": 0.12,
        "basis": "one hobbyist repository (jnbrooker/football-pred); off unless asked for",
    },
    "referee_shrink_k": {
        "value": REFEREE_SHRINK_K,
        "basis": "research section 8: about 80 matches for half weight on a referee's card rate",
    },
}


def settlement_table() -> list[dict[str, str]]:
    """Owner-reported coverage (8 December 2026) plus Sky Bet's own competition list."""
    owner = "owner-reported, 8 Dec 2026"
    rows: list[dict[str, str]] = [
        _rule("Bet365", "premier_league", "*", "carry_over_must_start", owner)
    ]
    for league in TOP_FIVE[1:]:
        for market in ("shots", "sot"):
            rows.append(_rule("Bet365", league, market, "carry_over_must_start", owner))
    rows.append(_rule("Bet365", "*", "*", "must_start", owner))
    rows += [_rule("Sky Bet", league, "*", "carry_over_any_part", owner) for league in TOP_FIVE]
    rows += [
        _rule("Sky Bet", league, "*", "carry_over_any_part", "Sky Bet help page; markets not read")
        for league in SKY_HELP_PAGE
    ]
    rows.append(_rule("Sky Bet", "*", "*", "any_part", "Sky Bet rules, search summary only"))
    rows.append(_rule("Paddy Power", "premier_league", "*", "carry_over_any_part", owner))
    rows.append(_rule("Paddy Power", "*", "*", "any_part", owner))
    return rows


def _rule(bookmaker: str, competition: str, market: str, rule: str, source: str) -> dict[str, str]:
    return {
        "bookmaker": bookmaker,
        "competition": competition,
        "market": market,
        "rule": rule,
        "source": source,
    }


def team_block(max_season: int) -> dict[str, Any]:
    block: dict[str, Any] = {}
    for stat, fit in odds_term.measure(max_season).items():
        row = asdict(fit)
        row.pop("stat")
        row.update(security="secure", source=TEAM_SOURCE, sample=f"{fit.test_rows} test rows")
        block[stat] = row
    return block


def player_block(max_season: int) -> dict[str, Any]:
    block: dict[str, Any] = {}
    for stat, fit in player_rates.measure(max_season).items():
        row = asdict(fit)
        row.pop("stat")
        row.update(
            prior_shrink_k=fit.shrink_k,
            penalty_taker_add=PENALTY_TAKER_ADD.get(stat, 0.0),
            driver=DRIVERS[stat],
            security="less_secure" if stat in LESS_SECURE else "secure",
            source=PLAYER_SOURCE,
            sample=f"{fit.starts_scored} starts, {fit.seasons}",
        )
        block[stat] = row
    return block


def minutes_block(max_season: int) -> dict[str, Any]:
    fit = minutes_tables.measure(max_season)
    return {
        "finish_shrink_k": fit.finish_shrink_k,
        "starter": fit.starter,
        "bench": fit.bench,  # the chance of coming on is the stated assumption until measured
        "security": "secure",
        "source": PLAYER_SOURCE,
        "sample": f"{fit.starts} starts, {fit.sub_appearances} sub appearances, {fit.seasons}",
    }


def cards_block(max_season: int) -> dict[str, Any]:
    fit = card_by_fouls.measure(max_season)
    return {
        "given_fouls": fit.given_fouls,
        "carded_per_start": fit.carded_per_start,
        "reference_cards_per_game": fit.reference_cards_per_game,
        "referee_shrink_k": REFEREE_SHRINK_K,
        "security": "secure",
        "source": PLAYER_SOURCE,
        "sample": f"{fit.starts} starts, {fit.seasons}",
    }


def build(max_team_season: int, max_player_season: int, generated: str) -> dict[str, Any]:
    return {
        "meta": {
            "version": VERSION,
            "generated": generated,
            "team_seasons_to": max_team_season,
            "player_seasons_to": max_player_season,
            "note": "season numbers: team data by start year, player data by end year",
        },
        "team": team_block(max_team_season),
        "player": player_block(max_player_season),
        "minutes": minutes_block(max_player_season),
        "cards": cards_block(max_player_season),
        "settlement": settlement_table(),
        "assumptions": ASSUMPTIONS,
    }


def read_trust(path: Path) -> dict[str, Any] | None:
    """The backtest's verdicts per stat, or None if the backtest has not been run."""
    if not path.exists():
        return None
    marks: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    missing = [block for block in TRUST_BLOCKS if block not in marks]
    if missing:
        raise ValueError(f"trust file {path} is missing {missing}")
    return marks


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--max-team-season", type=int, default=2025)
    parser.add_argument("--max-player-season", type=int, default=2026)
    parser.add_argument("--generated", required=True, help="date stamp, YYYY-MM-DD")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--trust", type=Path, default=DEFAULT_TRUST)
    args = parser.parse_args()
    raw = build(args.max_team_season, args.max_player_season, args.generated)
    marks = read_trust(args.trust)
    if marks is not None:
        raw = {**raw, "backtest": marks}
    shipped.parse(raw)  # fail here, not at pricing time, if anything is missing or implausible
    args.out.write_text(json.dumps(raw, indent=1) + "\n", encoding="utf-8")
    LOG.info("wrote %s", args.out)


if __name__ == "__main__":
    main()
