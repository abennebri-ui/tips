"""Position group for each player in a past match.

The pricing takes a lineup slot. FPL Core Insights lists each 2025/26 lineup in
formation order (goalkeeper, then each line right to left), so the slot can be
read from the formation, which is what a live scan gets from StatsHub. Where
no lineup file exists the player's usual group from earlier lineups is used,
and failing that his coarse position, which is marked so results can be split.
"""

from __future__ import annotations

from collections import Counter

import pandas as pd

LINEUP, USUAL, COARSE = "lineup", "usual", "coarse"
COARSE_GROUP = {"G": "GK", "D": "CB", "M": "CM", "F": "ST"}
OUTFIELD_SLOTS = 10


def _defence(count: int) -> list[str]:
    if count <= 3:
        return ["CB"] * count
    return ["FB", *["CB"] * (count - 2), "FB"]


def _attack(count: int) -> list[str]:
    if count == 3:
        return ["W", "ST", "W"]
    return ["ST"] * count


def _behind_striker(count: int) -> list[str]:
    """The line just behind the forwards in a four-line formation (4-2-3-1, 3-4-2-1)."""
    if count <= 2:
        return ["AM"] * count
    if count == 3:
        return ["W", "AM", "W"]
    return ["W", *["CM"] * (count - 2), "W"]


def _midfield(count: int, back_three: bool) -> list[str]:
    if count <= 3:
        return ["CM"] * count
    wide = "FB" if back_three else "W"  # wing-backs beside a back three
    return [wide, *["CM"] * (count - 2), wide]


def formation_groups(formation: str) -> tuple[str, ...]:
    """Groups for the ten outfield slots in lineup order, e.g. "4-2-3-1"."""
    try:
        lines = [int(part) for part in str(formation).split("-")]
    except ValueError as error:
        raise ValueError(f"formation {formation!r} is not of the form 4-2-3-1") from error
    if len(lines) < 3 or sum(lines) != OUTFIELD_SLOTS or min(lines) < 1:
        raise ValueError(f"formation {formation!r} does not describe ten outfield players")
    back_three = lines[0] == 3
    groups = _defence(lines[0])
    middle = lines[1:-1]
    for index, count in enumerate(middle):
        last_of_several = len(middle) > 1 and index == len(middle) - 1
        groups += _behind_striker(count) if last_of_several else _midfield(count, back_three)
    return tuple(groups + _attack(lines[-1]))


def _from_lineup(formation: str | float | None, slot: float | None) -> str | None:
    if formation is None or slot is None or pd.isna(formation) or pd.isna(slot):
        return None
    index = int(slot)
    if index == 0:
        return "GK"
    try:
        groups = formation_groups(str(formation))
    except ValueError:
        return None
    return groups[index - 1] if 1 <= index <= OUTFIELD_SLOTS else None


def assign_groups(players: pd.DataFrame) -> pd.DataFrame:
    """Add ``group`` and ``group_source`` to rows already in date order.

    A row's usual group is the commonest lineup group in the player's earlier
    matches only, so nothing from the match itself or later is used.
    """
    seen: dict[int, Counter[str]] = {}
    groups, sources = [], []
    for row in players.itertuples(index=False):
        from_lineup = _from_lineup(row.formation, row.slot) if row.started else None
        earlier = seen.get(row.player)
        if row.coarse == "G":
            group, source = "GK", LINEUP
        elif from_lineup is not None:
            group, source = from_lineup, LINEUP
        elif earlier:
            group, source = earlier.most_common(1)[0][0], USUAL
        else:
            group, source = COARSE_GROUP.get(row.coarse, "CM"), COARSE
        if from_lineup is not None:
            seen.setdefault(row.player, Counter())[from_lineup] += 1
        groups.append(group)
        sources.append(source)
    return players.assign(group=groups, group_source=sources)
