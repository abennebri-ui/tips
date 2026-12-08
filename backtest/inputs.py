"""Build the pricing command's request for a past match from what was known before it.

Only what a live scan can see is used: each team's averages over its last 20
league matches, the league's averages for the season so far, each player's
last 20 appearances and his totals for the season before. Nothing dated on or
after the match day is read.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

TEAM_STATS = ("shots", "sot", "corners", "fouls", "yellows")
PLAYER_LINES: dict[str, tuple[float, ...]] = {
    "shots": (0.5, 1.5, 2.5, 3.5),
    "sot": (0.5, 1.5, 2.5),
    "fouls": (0.5, 1.5, 2.5),
    "fouls_won": (0.5, 1.5, 2.5),
    "tackles": (0.5, 1.5, 2.5, 3.5),
}
CARD = "card"
LAST_MATCHES = 20
MIN_SEASON_MATCHES = 20  # below this the season's league average is too noisy to use
REFEREE_MATCHES = 50
FULL_MATCH = 90.0
OWN, CARRY = "own", "carry"
RULES = {
    "starter": {OWN: "must_start", CARRY: "carry_over_must_start"},
    "bench": {OWN: "any_part", CARRY: "carry_over_any_part"},
}


def team_rows(results: pd.DataFrame) -> pd.DataFrame:
    """One row per team per match: what it made and conceded, and where."""
    sides = []
    for side, other in (("home", "away"), ("away", "home")):
        frame = pd.DataFrame(
            {
                "season": results["season"],
                "date": results["date"],
                "code": results[f"{side}_code"],
                "at_home": side == "home",
            }
        )
        for stat in (*TEAM_STATS, "reds"):
            frame[stat] = results[f"{side}_{stat}"]
            frame[f"{stat}_against"] = results[f"{other}_{stat}"]
        sides.append(frame)
    return pd.concat(sides, ignore_index=True).sort_values("date").reset_index(drop=True)


def team_history(teams: pd.DataFrame, code: int, before: pd.Timestamp) -> dict[str, Any]:
    """Averages over the team's last 20 league matches before the date."""
    past = teams[(teams["code"] == code) & (teams["date"] < before)].tail(LAST_MATCHES)
    if past.empty:
        return {}
    return {
        stat: {
            "made_per_match": round(float(past[stat].mean()), 4),
            "conceded_per_match": round(float(past[f"{stat}_against"].mean()), 4),
            "matches": int(len(past)),
            "home_matches": int(past["at_home"].sum()),
        }
        for stat in TEAM_STATS
    }


def league_averages(teams: pd.DataFrame, season: int, before: pd.Timestamp) -> pd.Series:
    """Per-team per-match averages this season so far, or last season's early on."""
    so_far = teams[(teams["season"] == season) & (teams["date"] < before)]
    if len(so_far) >= 2 * MIN_SEASON_MATCHES:
        return so_far[[*TEAM_STATS, "reds"]].mean()
    last = teams[teams["season"] == season - 1]
    if last.empty:
        raise ValueError(f"no league averages available before {before.date()}")
    return last[[*TEAM_STATS, "reds"]].mean()


def referee_record(
    results: pd.DataFrame, referee: str, before: pd.Timestamp
) -> dict[str, float] | None:
    """Cards per game over the referee's most recent matches before the date."""
    if pd.isna(referee):
        return None
    past = results[(results["referee"] == referee) & (results["date"] < before)]
    past = past.tail(REFEREE_MATCHES)
    if past.empty:
        return None
    cards = past[["home_yellows", "away_yellows", "home_reds", "away_reds"]].sum(axis=1)
    return {"cards_per_game": round(float(cards.mean()), 4), "games": float(len(past))}


def _stat_block(
    past: pd.DataFrame, last_season: pd.DataFrame, stat: str, lines: tuple[float, ...]
) -> dict[str, Any] | None:
    """One stat's history, newest first; None if the stat was not collected."""
    if past[stat].isna().any():
        return None
    block: dict[str, Any] = {
        "lines": list(lines),
        "history": [
            [float(minutes), float(count), bool(started)]
            for minutes, count, started in zip(
                past["minutes"], past[stat], past["started"], strict=True
            )
        ],
    }
    if not last_season.empty and last_season[stat].notna().all():
        block["last_season"] = {
            "minutes": float(last_season["minutes"].sum()),
            "count": float(last_season[stat].sum()),
        }
    return block


def player_entry(row: Any, appearances: pd.DataFrame) -> dict[str, Any] | None:
    """The request entry for one player; ``appearances`` are his rows with minutes."""
    earlier = appearances[appearances["date"] < row.date]
    past = earlier.tail(LAST_MATCHES).iloc[::-1]
    last_season = earlier[earlier["season"] == row.season - 1]
    stats: dict[str, Any] = {}
    for stat, lines in PLAYER_LINES.items():
        block = _stat_block(past, last_season, stat, lines)
        if block is not None:
            stats[stat] = block
    if "fouls" in stats:
        stats[CARD] = {}
    if not stats:
        return None
    status = "starter" if row.started else "bench"
    rules = {book: dict.fromkeys(stats, rule) for book, rule in RULES[status].items()}
    starts = past[past["started"]]
    return {
        "name": str(row.player),
        "team": row.side,
        "position": row.group,
        "status": status,
        "starts": int(len(starts)),
        "full_matches": int((starts["minutes"] >= FULL_MATCH).sum()),
        "stats": stats,
        "rules": rules,
    }


def build_request(
    match: Any,
    squad: pd.DataFrame,
    appearances: dict[int, pd.DataFrame],
    teams: pd.DataFrame,
    results: pd.DataFrame,
) -> dict[str, Any]:
    """The request a live scan would have sent for this match with lineups confirmed."""
    averages = league_averages(teams, match.season, match.date)
    league_avg = {stat: round(float(averages[stat]), 4) for stat in TEAM_STATS}
    request: dict[str, Any] = {
        "competition": "premier_league",
        "bookmakers": [OWN, CARRY],
        "league_cards_per_game": round(2 * float(averages["yellows"] + averages["reds"]), 4),
        "odds": {
            "home": float(match.odds_home),
            "draw": float(match.odds_draw),
            "away": float(match.odds_away),
            "over25": float(match.odds_over25),
            "under25": float(match.odds_under25),
        },
        "teams": {
            side: {
                "league_avg": league_avg,
                "history": team_history(teams, getattr(match, f"{side}_code"), match.date),
            }
            for side in ("home", "away")
        },
    }
    referee = referee_record(results, match.referee, match.date)
    if referee is not None:
        request["referee"] = referee
    entries = (player_entry(row, appearances[row.player]) for row in squad.itertuples(index=False))
    request["players"] = [entry for entry in entries if entry is not None]
    return request
