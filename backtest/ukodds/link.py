"""From a vendor snapshot to the stand-clear test's price rows.

``snapshot_prices`` keeps the player markets the test uses, Overs only (the
feed carries almost no Unders), sportsbooks only, and the owner's books under
the names the settlement table uses. Exchanges are left out of every reference,
as the skill's own reference (StatsHub's books) holds none; fixed 9 December
2026, before any test result.

``link`` puts each row on an FPL match and player. A name is matched only
among the players who appeared in that match, so a price for someone who did
not play finds no one; such names are returned, not guessed.
"""

from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from typing import Any

import pandas as pd

from backtest.prices.names import find_player

STATS = {
    "Player Shots": "shots",
    "Player Shots On Target": "sot",
    "Player Fouls": "fouls",
    "Player Fouls Won": "fouls_won",
    "Player Tackles": "tackles",
    "To Be Shown A Card": "card",
}
CARD_LINE = 0.5
BOOK_NAMES = {"SkyBet": "Sky Bet", "PaddyPower": "Paddy Power"}
EXCHANGE = "exchange"
OVER = re.compile(r"^(?P<name>.+) Over (?P<line>\d+(?:\.\d+)?)$")
TEAMS = {
    "Arsenal": 3,
    "Aston Villa": 7,
    "Bournemouth": 91,
    "Brentford": 94,
    "Brighton": 36,
    "Chelsea": 8,
    "Coventry": 9,
    "Crystal Palace": 31,
    "Everton": 11,
    "Fulham": 54,
    "Hull": 88,
    "Ipswich": 40,
    "Leeds": 2,
    "Liverpool": 14,
    "Man City": 43,
    "Man Utd": 1,
    "Newcastle": 4,
    "Nottingham Forest": 17,
    "Sunderland": 56,
    "Tottenham": 6,
}
ROW_COLUMNS = [
    "event_id",
    "captured",
    "kick_off",
    "home",
    "away",
    "stat",
    "name",
    "line",
    "book",
    "price",
]


def team_code(team: str) -> int:
    """The FPL code of a team as the vendor names it."""
    if team not in TEAMS:
        raise ValueError(f"no team code on record for {team!r}")
    return TEAMS[team]


def _price(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) and value > 1.0 else None


def _selection(stat: str, row: Mapping[str, Any]) -> tuple[str, float] | None:
    """The player's name and line, or None for an Under or a name that contradicts its line."""
    name = str(row.get("selection_name") or "").strip()
    if stat == "card":
        return (name, CARD_LINE) if name else None
    found = OVER.match(name)
    if found is None or str(row.get("line")) != found["line"]:
        return None
    return found["name"].strip(), float(found["line"])


def _rows(markets: Sequence[Mapping[str, Any]]) -> list[tuple[str, str, float, str, float]]:
    out = []
    for market in markets:
        stat = STATS.get(str(market.get("market_name")))
        if stat is None:
            continue
        for row in market.get("selections") or []:
            chosen, price = _selection(stat, row), _price(row.get("odds"))
            if chosen is None or price is None or row.get("bookmaker_type") == EXCHANGE:
                continue
            book = str(row.get("bookmaker_name"))
            out.append((stat, chosen[0], chosen[1], BOOK_NAMES.get(book, book), price))
    return out


def snapshot_prices(doc: Mapping[str, Any]) -> pd.DataFrame:
    """One row per player, stat, line and book; a line quoted twice keeps the better price."""
    snapshot = doc["snapshot"]
    home, separator, away = str(snapshot["event_title"]).partition(" v ")
    if not separator:
        raise ValueError(f"not a match title: {snapshot['event_title']!r}")
    prices = pd.DataFrame(
        _rows(snapshot["markets"]), columns=["stat", "name", "line", "book", "price"]
    )
    prices = prices.sort_values("price", ascending=False, kind="stable").drop_duplicates(
        ["stat", "name", "line", "book"]
    )
    return (
        prices.sort_index()
        .assign(
            event_id=str(snapshot["event_id"]),
            captured=pd.Timestamp(doc["resolved_captured_at"]),
            kick_off=pd.Timestamp(snapshot["kickoff_utc"]),
            home=home.strip(),
            away=away.strip(),
        )[ROW_COLUMNS]
        .reset_index(drop=True)
    )


def _match_id(home: str, away: str, matches: pd.DataFrame) -> str:
    found = matches[
        (matches["home_code"] == team_code(home)) & (matches["away_code"] == team_code(away))
    ]
    if len(found) != 1:
        raise ValueError(f"no played match on record for {home} v {away}")
    return str(found["match_id"].iloc[0])


def link(
    rows: pd.DataFrame, matches: pd.DataFrame, played: pd.DataFrame, roster: pd.DataFrame
) -> tuple[pd.DataFrame, list[str]]:
    """Rows with ``match_id`` and FPL ``player``, and the names that matched nobody."""
    linked, unmatched = [], []
    for (home, away), group in rows.groupby(["home", "away"], sort=False):
        match_id = _match_id(str(home), str(away), matches)
        squad = roster[roster["player"].isin(played.loc[played["match_id"] == match_id, "player"])]
        codes = {name: find_player(name, squad) for name in group["name"].unique()}
        unmatched += [name for name, code in codes.items() if code is None]
        known = group[group["name"].map(codes).notna()]
        linked.append(
            known.assign(match_id=match_id, player=known["name"].map(codes).astype("int64"))
        )
    out = pd.concat(linked, ignore_index=True) if linked else rows.assign(match_id="", player=0)
    return out, unmatched
