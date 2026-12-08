"""What happened: each player's own count, and his count plus his replacement's.

The replacement is the team-mate who came on in the minute the starter went
off. Where the source's entry and exit minutes cannot be right (in 2025/26
most of them read zero) the minute is worked out from minutes played instead,
with one minute of slack, because that season's minutes for a starter and his
replacement sum to 89 more often than 90. When several came on together the
one with the same coarse position is preferred. This is an approximation of
how a bookmaker's substitute rule settles.
"""

from __future__ import annotations

import pandas as pd

STATS = ("shots", "sot", "tackles", "fouls", "fouls_won", "carded")
FULL_MATCH = 90.0
SLACK_MINUTES = 1.0


def _minutes_of_change(
    subs: pd.DataFrame, left: pd.DataFrame
) -> tuple[pd.Series, pd.Series, float]:
    """When each substitute came on and each starter went off, and the slack to allow.

    The recorded minutes are used only if every one of them is possible: nobody
    comes on, or goes off, in minute zero.
    """
    recorded = (subs["start_min"] > 0).all() and (left["finish_min"] > 0).all()
    if recorded:
        return subs["start_min"], left["finish_min"], 0.0
    return FULL_MATCH - subs["minutes"], left["minutes"], SLACK_MINUTES


def _pair_replacements(team: pd.DataFrame) -> dict[int, int]:
    """Starter row label -> replacement row label, for one team in one match.

    Two passes, so that a substitute in the same position is never taken by
    another starter who went off in the same minute.
    """
    subs = team[~team["started"] & (team["minutes"] > 0)]
    left = team[team["started"] & (team["minutes"] < FULL_MATCH)]
    came_on, went_off, slack = _minutes_of_change(subs, left)
    pairs: dict[int, int] = {}
    free = set(subs.index)
    for same_role_only in (True, False):
        for label in went_off.sort_values(kind="stable").index:
            if label in pairs:
                continue
            gaps = (came_on.loc[sorted(free)] - went_off[label]).abs()
            fits = [(gap, sub) for sub, gap in gaps.items() if gap <= slack]
            if same_role_only:
                fits = [
                    fit for fit in fits if subs.at[fit[1], "coarse"] == team.at[label, "coarse"]
                ]
            if fits:
                pairs[label] = min(fits)[1]
                free.discard(pairs[label])
    return pairs


def with_carry_over(players: pd.DataFrame) -> pd.DataFrame:
    """Add ``<stat>_carry`` columns: the starter's count plus his replacement's.

    Missing for anyone who did not start or did not play, and wherever either
    count is missing.
    """
    out = players.copy()
    for stat in STATS:
        out[f"{stat}_carry"] = float("nan")
    for _, team in out[out["minutes"] > 0].groupby(["match_id", "side"]):
        pairs = _pair_replacements(team)
        starters = team.index[team["started"]]
        replaced = [label for label in starters if label in pairs]
        for stat in STATS:
            total = team.loc[starters, stat].astype(float)
            extra = team.loc[[pairs[label] for label in replaced], stat].to_numpy(float)
            total.loc[replaced] = total.loc[replaced].to_numpy() + extra
            if stat == "carded":
                total = total.clip(upper=1.0)
            out.loc[starters, f"{stat}_carry"] = total
    return out
