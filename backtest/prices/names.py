"""Matching a bookmaker's or a data feed's player name to a roster player.

Shared by every price source that names players its own way (StatsHub, the
UK Odds API). Accents, case and punctuation are ignored, and a surname alone
is accepted only where the first names do not contradict each other.
"""

from __future__ import annotations

import re
import unicodedata

import pandas as pd

LETTERS = str.maketrans(
    {
        "ø": "o",
        "Ø": "O",
        "ß": "ss",
        "ı": "i",
        "æ": "ae",
        "Æ": "Ae",
        "œ": "oe",
        "đ": "d",
        "Đ": "D",
        "ł": "l",
        "Ł": "L",
        "þ": "th",
    }
)
APOSTROPHES = re.compile(r"['’`´]")


def normalise(name: str) -> str:
    """Lower case, accents and apostrophes removed, other punctuation as spaces.

    Letters that do not decompose (ø, ß, ı and the like) are spelled out first,
    so "Ødegaard" and "Odegaard", "O'Shea" and "OShea" agree.
    """
    spelled = APOSTROPHES.sub("", name.translate(LETTERS))
    plain = unicodedata.normalize("NFKD", spelled).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z]+", " ", plain.lower()).strip()


def _within(full: str, words: set[str]) -> bool:
    """Every word of one name is in the other; a blank name fits nobody."""
    have = set(full.split())
    return bool(have) and (words <= have or have <= words)


def _same_surname(candidate: str, wanted: str) -> bool:
    """Same last word, and first names that do not contradict each other."""
    have, want = candidate.split(), wanted.split()
    if not have or have[-1] != want[-1]:
        return False
    return len(have) == 1 or len(want) == 1 or have[0][0] == want[0][0]


def _same_initial(full: str, wanted: str) -> bool:
    """First names do not contradict: either name is one word, or the initials agree."""
    have, want = full.split(), wanted.split()
    return len(have) < 2 or len(want) < 2 or have[0][0] == want[0][0]


def find_player(name: str, roster: pd.DataFrame) -> int | None:
    """The roster player this name belongs to, or None unless exactly one fits.

    ``roster`` has ``player`` with normalised ``full`` and ``web`` names. Tried in
    turn: the full name, the short name, every word of one name inside the other,
    and the surname where the first names share an initial (so a price for an
    absent player is not credited to a team-mate with the same surname). A
    one-word short name counts only when the full name does not contradict the
    first name ("Jack Fletcher" is not Tyler Fletcher, short name "Fletcher").
    """
    wanted = normalise(name)
    words = set(wanted.split())
    if not words:
        return None
    tests = (
        (roster["full"] == wanted) & (roster["full"] != ""),
        (roster["web"] == wanted) & (roster["web"] != ""),
        roster["full"].map(lambda full: _within(full, words)),
        roster["full"].map(lambda full: _same_surname(full, wanted)),
        roster["web"].map(lambda web: _same_surname(web, wanted))
        & roster["full"].map(lambda full: _same_initial(full, wanted)),
    )
    for test in tests:
        found = roster.loc[test.astype(bool), "player"].unique()
        if len(found) == 1:
            return int(found[0])
    return None


def roster_names(names: pd.DataFrame) -> pd.DataFrame:
    """Player codes with the normalised names used for matching."""
    full = (names["first_name"].fillna("") + " " + names["second_name"].fillna("")).map(normalise)
    return pd.DataFrame(
        {"player": names["player"], "full": full, "web": names["web_name"].map(normalise)}
    )
