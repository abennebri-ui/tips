"""Load the two public data sets the constants are measured on.

Team matches: the football-data.co.uk mirror at
https://github.com/xgabora/Club-Football-Match-Data-2000-2025 (Matches.csv).
Player matches: FBref match logs from
https://github.com/JaseZiv/worldfootballR_data (.rds files per league).

Files are read from a local folder (default ``data/``) that is not committed.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path("data")
TEAM_STATS: dict[str, tuple[str, str]] = {
    "shots": ("HomeShots", "AwayShots"),
    "sot": ("HomeTarget", "AwayTarget"),
    "corners": ("HomeCorners", "AwayCorners"),
    "fouls": ("HomeFouls", "AwayFouls"),
    "yellows": ("HomeYellow", "AwayYellow"),
}
TOP_DIVISIONS = ("E0", "D1", "I1", "SP1", "F1")
FIT_DIVISIONS = ("E0", "E1", "D1", "I1", "SP1", "F1")
FBREF_LEAGUES = ("ENG", "ESP", "ITA", "GER", "FRA")
POSITION_GROUPS = {
    "FW": "ST",
    "LW": "W",
    "RW": "W",
    "LM": "W",
    "RM": "W",
    "AM": "AM",
    "CM": "CM",
    "DM": "CM",
    "LB": "FB",
    "RB": "FB",
    "WB": "FB",
    "CB": "CB",
    "GK": "GK",
}
OUTFIELD = ("ST", "W", "AM", "CM", "FB", "CB")
MISC_COLUMNS = ["CrdY", "CrdR", "Fls", "Fld"]
SUMMARY_COLUMNS = ["Sh", "SoT", "Tkl"]


def require(path: Path, what: str) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"{what} not found at {path}; see measurement/data.py for sources")
    return path


def load_team_matches(
    data_dir: Path = DATA_DIR, divisions: tuple[str, ...] = FIT_DIVISIONS, min_season: int = 2012
) -> pd.DataFrame:
    """One row per team per match: counts made and conceded, venue and fair match odds."""
    path = require(data_dir / "xgabora" / "Matches.csv", "football-data match file")
    raw = pd.read_csv(path, low_memory=False)
    raw["date"] = pd.to_datetime(raw["MatchDate"])
    raw["season"] = np.where(
        raw["date"].dt.month >= 7, raw["date"].dt.year, raw["date"].dt.year - 1
    )
    raw = raw[raw["Division"].isin(divisions) & (raw["season"] >= min_season)]
    raw = raw.dropna(subset=[c for pair in TEAM_STATS.values() for c in pair]).reset_index(
        drop=True
    )
    sides = [_one_side(raw, home=True), _one_side(raw, home=False)]
    out = pd.concat(sides, ignore_index=True).sort_values(["date", "mid", "home"])
    return out.reset_index(drop=True)


def _one_side(raw: pd.DataFrame, *, home: bool) -> pd.DataFrame:
    side = pd.DataFrame(
        {
            "lg": raw["Division"],
            "season": raw["season"],
            "date": raw["date"],
            "mid": raw.index,
            "team": raw["HomeTeam"] if home else raw["AwayTeam"],
            "opp": raw["AwayTeam"] if home else raw["HomeTeam"],
            "home": int(home),
        }
    )
    for stat, (home_col, away_col) in TEAM_STATS.items():
        side[stat] = raw[home_col] if home else raw[away_col]
        side[stat + "_ag"] = raw[away_col] if home else raw[home_col]
    implied = 1 / raw[["OddHome", "OddDraw", "OddAway"]]
    total = implied.sum(axis=1)
    p_home, p_away = implied["OddHome"] / total, implied["OddAway"] / total
    side["sup"] = (p_home - p_away) if home else (p_away - p_home)
    over, under = 1 / raw["Over25"], 1 / raw["Under25"]
    side["pover"] = over / (over + under)
    return side


def load_player_matches(kind: str, data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """FBref player-match rows ("summary": shots, tackles; "misc": fouls, cards).

    Adds: start (starter flag), slot (which starting place the row belongs to),
    pg (position group), slot_pg (position group of the slot's starter).
    """
    if kind not in ("summary", "misc"):
        raise ValueError(f"kind must be 'summary' or 'misc', got {kind!r}")
    cache = data_dir / "fbref" / f"{kind}.pkl"
    table = pd.read_pickle(cache) if cache.exists() else _build_player_table(kind, data_dir)
    table = table[table["ok"]].sort_values(["lg", "season", "mid", "Home_Away", "ord"])
    table = table.reset_index(drop=True)
    table["slot"] = table.groupby("tm")["start"].cumsum()
    starters = table[table["start"]].set_index(["tm", "slot"])["pg"]
    table["slot_pg"] = pd.MultiIndex.from_frame(table[["tm", "slot"]]).map(starters)
    table["date"] = pd.to_datetime(table["Match_Date"])
    return table


def _build_player_table(kind: str, data_dir: Path) -> pd.DataFrame:
    """Read the raw .rds files and mark starters by walking each side's playing-time slots."""
    import pyreadr

    columns = SUMMARY_COLUMNS if kind == "summary" else MISC_COLUMNS
    keep = ["MatchURL", "Match_Date", "Team", "Home_Away", "Player_Href", "Pos", "Min"]
    frames = []
    for league in FBREF_LEAGUES:
        path = require(data_dir / "fbref" / f"{league}_{kind}.rds", f"FBref {kind} log")
        frame = next(iter(pyreadr.read_r(str(path)).values()))
        frame = frame[keep + ["Season_End_Year"] + columns].copy()
        frame["lg"], frame["ord"] = league, np.arange(len(frame))
        frames.append(frame)
    table = pd.concat(frames, ignore_index=True)
    for column in ["Min"] + columns:
        table[column] = pd.to_numeric(table[column], errors="coerce")
    table = table.dropna(subset=["Min"])
    table["season"] = table["Season_End_Year"].astype(int)
    table["mid"] = table["MatchURL"].str.extract(r"matches/([0-9a-f]+)/")[0]
    table["pid"] = table["Player_Href"].str.extract(r"players/([0-9a-f]+)/")[0]
    table["tm"] = table["mid"] + "_" + table["Home_Away"]
    table = table.sort_values(["lg", "season", "mid", "Home_Away", "ord"]).reset_index(drop=True)
    table["start"] = _starter_flags(table["Min"].to_numpy(), table["tm"].to_numpy())
    table["ok"] = table.groupby("tm")["start"].transform("sum") == 11
    first_position = table["Pos"].fillna("").str.split(",").str[0]
    table["pg"] = first_position.map(POSITION_GROUPS).fillna("OTH")
    return table


def _starter_flags(minutes: np.ndarray, team_match: np.ndarray) -> np.ndarray:
    """FBref lists each substitute under the player he replaced; a new slot starts
    when the running minutes of the current slot would pass 90."""
    flags = np.zeros(len(minutes), dtype=bool)
    running, previous = 0.0, None
    for i in range(len(minutes)):
        new_slot = team_match[i] != previous or running >= 90 or running + minutes[i] > 90
        if new_slot:
            flags[i], running, previous = True, minutes[i], team_match[i]
        else:
            running += minutes[i]
    return flags
