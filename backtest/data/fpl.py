"""Premier League player-match rows from FPL Core Insights.

Source: https://github.com/olbauday/FPL-Core-Insights (folder ``data/``), three
seasons from 2024/25. Neither season after 2024/25 was seen when the pricing
constants were measured, and the counts come from a different provider than
the FBref logs the constants rest on, so this is an independent test.

Layout quirks handled here:
  2024/25   one merged file per table; no lineups, no unused substitutes
  2025/26   one folder per gameweek; ``start_min`` is unreliable, so starters
            come from ``lineups.csv`` (which also gives the formation slot)
  2026/27   one folder per gameweek; numbers arrive as text; ``tackles`` is
            empty; no lineups file

Players are keyed by ``player_code``, which is stable across seasons (the
per-season ``player_id`` is not).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEASONS = {2025: "2024-2025", 2026: "2025-2026", 2027: "2026-2027"}
LEAGUE_FOLDER = Path("By Tournament") / "Premier League"
STAT_COLUMNS = {
    "shots": "total_shots",
    "sot": "shots_on_target",
    "tackles": "tackles",
    "fouls": "fouls_committed",
    "fouls_won": "was_fouled",
}
COARSE = {"Goalkeeper": "G", "Defender": "D", "Midfielder": "M", "Forward": "F"}
PLAYER_COLUMNS = [
    "season",
    "match_id",
    "date",
    "gw",
    "player",
    "name",
    "coarse",
    "side",
    "started",
    "minutes",
    *STAT_COLUMNS,
    "carded",
    "start_min",
    "finish_min",
    "formation",
    "slot",
]


def _table(root: Path, season: int, name: str) -> pd.DataFrame:
    """One table for a season, whichever layout that season uses; empty if absent."""
    folder = root / SEASONS[season]
    merged = folder / name / f"{name}.csv"
    top = folder / f"{name}.csv"
    if merged.exists():
        return pd.read_csv(merged, low_memory=False)
    if top.exists():
        return pd.read_csv(top, low_memory=False)
    parts = [
        pd.read_csv(path, low_memory=False)
        for path in sorted((folder / LEAGUE_FOLDER).glob(f"GW*/{name}.csv"))
    ]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def load_matches(root: Path, season: int) -> pd.DataFrame:
    """One row per match: id, kick-off date, gameweek and the two team codes."""
    if season not in SEASONS:
        raise ValueError(f"season must be one of {sorted(SEASONS)}, got {season!r}")
    raw = _table(root, season, "matches")
    if raw.empty:
        raise FileNotFoundError(f"no matches file for {SEASONS[season]} under {root}")
    if "finished" in raw:
        raw = raw[raw["finished"].astype(str).str.lower() == "true"]
    kickoff = pd.to_datetime(raw["kickoff_time"], utc=True, format="mixed").dt.tz_localize(None)
    return pd.DataFrame(
        {
            "season": season,
            "match_id": raw["match_id"],
            "date": kickoff.dt.normalize(),
            "gw": pd.to_numeric(raw["gameweek"], errors="coerce").astype(int),
            "home_code": pd.to_numeric(raw["home_team"], errors="coerce").astype(int),
            "away_code": pd.to_numeric(raw["away_team"], errors="coerce").astype(int),
        }
    ).drop_duplicates("match_id")


def _numeric(frame: pd.DataFrame, column: str) -> pd.Series:
    if column not in frame:
        return pd.Series(np.nan, index=frame.index)
    return pd.to_numeric(frame[column], errors="coerce")


def _stats(raw: pd.DataFrame, minutes: pd.Series) -> pd.DataFrame:
    """Counts per stat. A blank means zero, unless the whole column is blank
    (the stat was not collected that season), which stays missing."""
    out = {}
    for stat, column in STAT_COLUMNS.items():
        values = _numeric(raw, column)
        collected = values[minutes > 0].notna().any()
        out[stat] = values.fillna(0.0) if collected else values
    return pd.DataFrame(out, index=raw.index)


def _side_of(code: pd.Series, rows: pd.DataFrame) -> pd.Series:
    side = pd.Series(None, index=rows.index, dtype=object)
    side = side.mask(code == rows["home_code"], "home")
    return side.mask(code == rows["away_code"], "away")


def _sides(rows: pd.DataFrame, root: Path, season: int) -> pd.Series:
    """Which team each row played for: the team he was at that gameweek, or
    failing that the team the season's player list puts him at."""
    final = _side_of(rows["final_team"], rows)
    history = _table(root, season, "team_history")
    if history.empty:
        return final
    at_gameweek = rows[["player_id", "gw"]].merge(history, on=["player_id", "gw"], how="left")
    return _side_of(at_gameweek["team_code"].set_axis(rows.index), rows).fillna(final)


def _carded(rows: pd.DataFrame, root: Path, season: int) -> pd.Series:
    """1 if booked or sent off, from the gameweek table; missing when he played
    twice in the gameweek or the table does not exist."""
    weekly = _table(root, season, "player_gameweek_stats")
    if weekly.empty or "yellow_cards" not in weekly:
        return pd.Series(np.nan, index=rows.index)
    cards = _numeric(weekly, "yellow_cards").fillna(0) + _numeric(weekly, "red_cards").fillna(0)
    weekly = pd.DataFrame(
        {"player_id": weekly["id"], "gw": _numeric(weekly, "gw"), "carded": (cards > 0) * 1.0}
    ).drop_duplicates(["player_id", "gw"])
    joined = rows[["player_id", "gw"]].merge(weekly, on=["player_id", "gw"], how="left")
    once = rows.groupby(["player_id", "gw"])["match_id"].transform("count") == 1
    return joined["carded"].set_axis(rows.index).where(once)


def _lineups(rows: pd.DataFrame, root: Path, season: int) -> pd.DataFrame:
    """Starter flag, side, formation and slot from the lineups file where there is one."""
    lineups = _table(root, season, "lineups")
    if lineups.empty:
        return pd.DataFrame(index=rows.index, columns=["is_starting", "team_side", "formation"])
    lineups = lineups.assign(slot=lineups.groupby(["match_id", "team_side"]).cumcount())
    keep = ["match_id", "player_id", "is_starting", "team_side", "formation", "slot"]
    joined = rows[["match_id", "player_id"]].merge(
        lineups[keep].drop_duplicates(["match_id", "player_id"]),
        on=["match_id", "player_id"],
        how="left",
    )
    return joined.set_axis(rows.index)


def load_player_matches(root: Path, season: int) -> pd.DataFrame:
    """One row per player per match he was in the squad for, in date order."""
    matches = load_matches(root, season)
    raw = _table(root, season, "playermatchstats")
    players = _table(root, season, "players").rename(columns={"team_code": "final_team"})
    if raw.empty or players.empty:
        raise FileNotFoundError(f"no player files for {SEASONS[season]} under {root}")
    rows = raw.merge(matches, on="match_id", how="inner").merge(
        players[["player_id", "player_code", "web_name", "position", "final_team"]],
        on="player_id",
        how="inner",
    )
    rows = rows.reset_index(drop=True)
    minutes = _numeric(rows, "minutes_played").fillna(0.0)
    start_min, lineup = _numeric(rows, "start_min"), _lineups(rows, root, season)
    from_lineup = lineup["is_starting"].notna()
    if from_lineup.any():  # a season with lineups: anyone not listed did not start
        started = (lineup["is_starting"] == True).to_numpy()  # noqa: E712
    else:
        started = (start_min == 0).to_numpy()
    out = pd.DataFrame(
        {
            "season": season,
            "match_id": rows["match_id"],
            "date": rows["date"],
            "gw": rows["gw"],
            "player": rows["player_code"],
            "name": rows["web_name"],
            "coarse": rows["position"].map(COARSE),
            "side": lineup["team_side"].where(from_lineup, _sides(rows, root, season)),
            "started": started & (minutes > 0).to_numpy(),
            "minutes": minutes,
            **_stats(rows, minutes),
            "carded": _carded(rows, root, season),
            "start_min": start_min,
            "finish_min": _numeric(rows, "finish_min"),
            "formation": lineup["formation"],
            "slot": lineup.get("slot", np.nan),
        }
    )
    return out[PLAYER_COLUMNS].sort_values(["date", "match_id", "side"]).reset_index(drop=True)


def load_names(root: Path, season: int) -> pd.DataFrame:
    """Each player's code with his first, second and short names, for matching other sources."""
    players = _table(root, season, "players")
    if players.empty:
        raise FileNotFoundError(f"no players file for {SEASONS[season]} under {root}")
    out = pd.DataFrame({"player": players["player_code"], "web_name": players["web_name"]})
    for column in ("first_name", "second_name"):
        out[column] = players[column] if column in players.columns else ""
    return out.drop_duplicates("player").reset_index(drop=True)


def load_all(root: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every season's matches and player rows, oldest first."""
    matches = pd.concat([load_matches(root, season) for season in SEASONS], ignore_index=True)
    players = pd.concat(
        [load_player_matches(root, season) for season in SEASONS], ignore_index=True
    )
    return matches.sort_values("date").reset_index(drop=True), players
