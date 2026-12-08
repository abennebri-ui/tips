"""Premier League results with match odds, team counts and referees.

Source: https://www.football-data.co.uk/mmz4281/<season>/E0.csv, saved as
``E0_<season>.csv`` (season written 2425, 2526, ...). The same publisher's
files, through a mirror, are what the team constants were measured on.
The Bet365 prices used are the pre-match ones (``B365H`` and so on), not the
closing ones.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

FILES = {2025: "E0_2425.csv", 2026: "E0_2526.csv", 2027: "E0_2627.csv"}
# football-data team name -> the team code FPL Core Insights uses
TEAM_CODES = {
    "Arsenal": 3,
    "Aston Villa": 7,
    "Bournemouth": 91,
    "Brentford": 94,
    "Brighton": 36,
    "Burnley": 90,
    "Chelsea": 8,
    "Coventry": 9,
    "Crystal Palace": 31,
    "Everton": 11,
    "Fulham": 54,
    "Hull": 88,
    "Ipswich": 40,
    "Leeds": 2,
    "Leicester": 13,
    "Liverpool": 14,
    "Man City": 43,
    "Man United": 1,
    "Newcastle": 4,
    "Nott'm Forest": 17,
    "Southampton": 20,
    "Sunderland": 56,
    "Tottenham": 6,
    "West Ham": 21,
    "Wolves": 39,
}
STAT_COLUMNS = {
    "shots": ("HS", "AS"),
    "sot": ("HST", "AST"),
    "corners": ("HC", "AC"),
    "fouls": ("HF", "AF"),
    "yellows": ("HY", "AY"),
    "reds": ("HR", "AR"),
}
ODDS_COLUMNS = {
    "odds_home": "B365H",
    "odds_draw": "B365D",
    "odds_away": "B365A",
    "odds_over25": "B365>2.5",
    "odds_under25": "B365<2.5",
}


def load_results(folder: Path, season: int) -> pd.DataFrame:
    """One row per match: date, team codes, referee, odds and both sides' counts."""
    if season not in FILES:
        raise ValueError(f"season must be one of {sorted(FILES)}, got {season!r}")
    path = folder / FILES[season]
    if not path.exists():
        raise FileNotFoundError(f"football-data file not found at {path}")
    raw = pd.read_csv(path, encoding="utf-8-sig").dropna(subset=["HomeTeam", "AwayTeam"])
    unknown = sorted((set(raw["HomeTeam"]) | set(raw["AwayTeam"])) - set(TEAM_CODES))
    if unknown:
        raise ValueError(f"no team code on record for {unknown}")
    out = pd.DataFrame(
        {
            "season": season,
            "date": pd.to_datetime(raw["Date"], format="%d/%m/%Y"),
            "home": raw["HomeTeam"],
            "away": raw["AwayTeam"],
            "home_code": raw["HomeTeam"].map(TEAM_CODES),
            "away_code": raw["AwayTeam"].map(TEAM_CODES),
            "referee": raw["Referee"].astype("string").str.strip(),
        }
    )
    for name, column in ODDS_COLUMNS.items():
        out[name] = pd.to_numeric(raw[column], errors="coerce")
    for stat, (home, away) in STAT_COLUMNS.items():
        out[f"home_{stat}"] = pd.to_numeric(raw[home], errors="coerce")
        out[f"away_{stat}"] = pd.to_numeric(raw[away], errors="coerce")
    return out.sort_values("date").reset_index(drop=True)


def load_all(folder: Path) -> pd.DataFrame:
    return pd.concat([load_results(folder, season) for season in FILES], ignore_index=True)
