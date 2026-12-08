"""Join pulled prices to the walk-forward predictions and outcomes.

A price row names the match and player as StatsHub does. Here each is tied to
the same match and player in the outcome data, and each bookmaker's price
becomes one bet judged under that bookmaker's settlement rule: the count that
settles it (the player's own, or his own plus his replacement's) and whether
it stands at all (void if he did not start, or did not play).
"""

from __future__ import annotations

import re
import unicodedata

import pandas as pd

from fairprice.settlement import Rule, RuleEntry, lookup_rule

COMPETITION = "premier_league"
BOOKS = {"bet365": "Bet365", "sky_bet": "Sky Bet", "paddy_power": "Paddy Power"}
OWN, CARRY = "own", "carry"
BET, NOT_STARTED, NOT_PLAYED = "bet", "void: did not start", "void: did not play"
NO_NAME, NO_LINE = "name not matched", "line not priced"
TEAM_SLUGS = {
    "arsenal": 3,
    "aston-villa": 7,
    "bournemouth": 91,
    "brentford": 94,
    "brighton-hove-albion": 36,
    "chelsea": 8,
    "coventry-city": 9,
    "crystal-palace": 31,
    "everton": 11,
    "fulham": 54,
    "hull-city": 88,
    "ipswich-town": 40,
    "leeds-united": 2,
    "liverpool": 14,
    "manchester-city": 43,
    "manchester-united": 1,
    "newcastle-united": 4,
    "nottingham-forest": 17,
    "sunderland": 56,
    "tottenham-hotspur": 6,
}
LINE_KEY = ["match_id", "player", "stat", "kind", "line"]
BET_COLUMNS = [
    "match",
    "match_id",
    "date",
    "team",
    "name",
    "player",
    "stat",
    "line",
    "book",
    "price",
    "best",
    "status",
    "started",
    "kind",
    "p",
    "hit",
]


def normalise(name: str) -> str:
    """Lower case, accents and punctuation removed, single spaces."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z]+", " ", plain.lower()).strip()


def team_code(team: str) -> int:
    """The FPL code of a team named as StatsHub names it."""
    slug = normalise(team).replace(" ", "-")
    if slug not in TEAM_SLUGS:
        raise ValueError(f"no team code on record for {team!r}")
    return TEAM_SLUGS[slug]


def match_teams(match: str) -> tuple[int, int]:
    """Home and away team codes from a StatsHub match id such as 'chelsea-v-liverpool.0ve1isv'."""
    home, separator, away = match.split(".")[0].partition("-v-")
    if not separator:
        raise ValueError(f"{match!r} is not a StatsHub match id")
    return team_code(home), team_code(away)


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


def find_player(name: str, roster: pd.DataFrame) -> int | None:
    """The roster player this name belongs to, or None unless exactly one fits.

    ``roster`` has ``player`` with normalised ``full`` and ``web`` names. Tried in
    turn: the full name, the short name, every word of one name inside the other,
    and the surname where the first names share an initial (so a price for an
    absent player is not credited to a team-mate with the same surname).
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
        roster["web"].map(lambda web: _same_surname(web, wanted)),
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


def bet_kind(rule: Rule, started: bool) -> str | None:
    """Which count settles the bet, or None where the rule voids it for a substitute."""
    if not started:
        return None if rule.needs_start else OWN
    return CARRY if rule.carries_over else OWN


def _match_ids(prices: pd.DataFrame, matches: pd.DataFrame, season: int) -> pd.DataFrame:
    codes = pd.DataFrame(
        [(match, *match_teams(match)) for match in prices["match"].unique()],
        columns=["match", "home_code", "away_code"],
    )
    fixtures = matches.loc[matches["season"] == season, ["match_id", "home_code", "away_code"]]
    found = codes.merge(fixtures, on=["home_code", "away_code"], how="left")
    if found["match_id"].isna().any():
        missing = found.loc[found["match_id"].isna(), "match"].tolist()
        raise ValueError(f"no played match on record for {missing}")
    out = prices.merge(found, on="match", validate="many_to_one")
    code = out["team"].map(team_code)
    stray = out[(code != out["home_code"]) & (code != out["away_code"])]
    if not stray.empty:
        pairs = sorted(set(zip(stray["team"], stray["match"], strict=True)))
        raise ValueError(f"not one of the two teams in the match: {pairs}")
    return out.assign(side=(code == out["home_code"]).map({True: "home", False: "away"}))


def _players(rows: pd.DataFrame, played: pd.DataFrame, roster: pd.DataFrame) -> pd.DataFrame:
    """Add the player code and whether he started; mark names with no match."""
    out = []
    for (match_id, side), group in rows.groupby(["match_id", "side"]):
        here = played[(played["match_id"] == match_id) & (played["side"] == side)]
        squad = roster[roster["player"].isin(here["player"])]
        names = group["player"].unique()
        codes = {name: find_player(name, squad) for name in names}
        known = {name: find_player(name, roster) for name in names if codes[name] is None}
        started = dict(zip(here["player"], here["started"], strict=True))
        began = {name: started.get(code) for name, code in codes.items()}
        seen = {name: known.get(name) is not None for name in names}
        out.append(
            group.rename(columns={"player": "name"}).assign(
                player=group["player"].map(codes).astype("float64").to_numpy(),
                started=group["player"].map(began).to_numpy(),
                seen=group["player"].map(seen).to_numpy(),
            )
        )
    return pd.concat(out, ignore_index=True)


def _status(row: pd.Series, rules: tuple[RuleEntry, ...]) -> tuple[str, str | None]:
    if pd.isna(row["player"]):
        return (NOT_PLAYED if row["seen"] else NO_NAME), None
    rule, _ = lookup_rule(row["book"], COMPETITION, row["stat"], rules)
    kind = bet_kind(rule, bool(row["started"]))
    return (BET, kind) if kind is not None else (NOT_STARTED, None)


def _appearances(lines: pd.DataFrame, appeared: pd.DataFrame | None) -> pd.DataFrame:
    """Who played in each match and whether he started; from the lines if not given."""
    source = lines if appeared is None else appeared
    return source[["match_id", "player", "side", "started"]].drop_duplicates(["match_id", "player"])


def _checked(lines: pd.DataFrame) -> pd.DataFrame:
    priced = lines[[*LINE_KEY, "p", "hit"]]
    if priced.duplicated(LINE_KEY).any():
        raise ValueError("the fair prices must hold one row per match, player, stat, kind and line")
    return priced


def to_bets(
    prices: pd.DataFrame,
    lines: pd.DataFrame,
    names: pd.DataFrame,
    matches: pd.DataFrame,
    rules: tuple[RuleEntry, ...],
    season: int,
    appeared: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """One row per bookmaker price, with the fair chance and the result where it stood.

    ``lines`` holds one model's walk-forward rows. ``appeared`` lists everyone who
    played (``match_id``, ``player``, ``side``, ``started``), goalkeepers included;
    without it the players in ``lines`` are used. ``status`` says whether the bet
    stood ("bet") or why it is left out.
    """
    priced = _checked(lines)
    played = _appearances(lines, appeared)
    if prices["other"].isna().any():
        raise ValueError("the best price anywhere is missing from some price rows")
    rows = _players(_match_ids(prices, matches, season), played, roster_names(names))
    rows = rows.assign(best=rows[["other", *BOOKS]].max(axis=1))
    long = rows.melt(
        id_vars=[c for c in rows.columns if c not in BOOKS],
        value_vars=list(BOOKS),
        var_name="book",
        value_name="price",
    ).dropna(subset=["price"])
    long = long.assign(book=long["book"].map(BOOKS))
    verdicts = [_status(row, rules) for _, row in long.iterrows()]
    long = long.assign(status=[v[0] for v in verdicts], kind=[v[1] for v in verdicts])
    twice = long["player"].notna() & long.duplicated(["match_id", "player", "stat", "line", "book"])
    if twice.any():
        raise ValueError(f"priced more than once: {sorted(set(long.loc[twice, 'name']))}")
    out = long.merge(priced, on=LINE_KEY, how="left")
    unpriced = (out["status"] == BET) & out["p"].isna()
    out = out.assign(status=out["status"].where(~unpriced, NO_LINE))
    dates = lines.drop_duplicates("match_id").set_index("match_id")["date"]
    return out.assign(date=out["match_id"].map(dates))[BET_COLUMNS]
