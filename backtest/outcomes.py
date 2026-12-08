"""What happened: each player's own count, and his count plus his replacement's.

The replacement is the team-mate who came on in the minute the starter went
off. When several came on together the one with the same coarse position is
preferred. This is an approximation of how a bookmaker's substitute rule
settles and is only possible where the source records entry and exit minutes.
"""

from __future__ import annotations

import pandas as pd

STATS = ("shots", "sot", "tackles", "fouls", "fouls_won", "carded")
FULL_MATCH = 90.0


def _pair_replacements(team: pd.DataFrame) -> dict[int, int]:
    """Starter row label -> replacement row label, for one team in one match."""
    subs = team[~team["started"] & (team["minutes"] > 0) & team["start_min"].notna()]
    left = team[team["started"] & (team["minutes"] < FULL_MATCH) & team["finish_min"].notna()]
    pairs: dict[int, int] = {}
    free = set(subs.index)
    for label, starter in left.sort_values("finish_min").iterrows():
        same_minute = [s for s in free if subs.at[s, "start_min"] == starter["finish_min"]]
        if not same_minute:
            continue
        same_role = [s for s in same_minute if subs.at[s, "coarse"] == starter["coarse"]]
        chosen = (same_role or same_minute)[0]
        pairs[label] = chosen
        free.discard(chosen)
    return pairs


def with_carry_over(players: pd.DataFrame) -> pd.DataFrame:
    """Add ``<stat>_carry`` columns: the starter's count plus his replacement's.

    Missing where entry and exit minutes are not recorded for the match.
    """
    out = players.copy()
    for stat in STATS:
        out[f"{stat}_carry"] = float("nan")
    timed = out[out["start_min"].notna() & (out["minutes"] > 0)]
    for _, team in timed.groupby(["match_id", "side"]):
        pairs = _pair_replacements(team)
        starters = team.index[team["started"]]
        for stat in STATS:
            own = team.loc[starters, stat]
            extra = pd.Series(
                {label: team.at[pairs[label], stat] for label in starters if label in pairs},
                dtype=float,
            )
            total = own.add(extra, fill_value=0.0)
            if stat == "carded":
                total = total.clip(upper=1.0)
            out.loc[starters, f"{stat}_carry"] = total
    return out
