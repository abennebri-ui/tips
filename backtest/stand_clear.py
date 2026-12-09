"""Do prices that stand clear of the market win? The pre-registered test.

Committed before any price was pulled from the UK Odds API (milestone 4 plan,
design decision 6), so the pass mark cannot move after the results are seen.

For one snapshot (a fixed time before kick-off) every price at the owner's
three books is put through the skill's own gate: the reference is the best
price at the other books, the bookmaker being judged left out, with another of
the owner's books converted to the judged book's settlement rule. Bets are on
starters only and settled on the count each book's rule uses. One bet per
player, stat and line: the owner's best price, chosen on price alone (a tie
goes to the first book alphabetically); if that price cannot be judged, the
line has no bet. The fair chances are the shipped model's ("new") from the
walk-forward, and the gate is the shipped one, pinned below.

The verdict over the bets the gate passed:
  value shown       return above zero with its 95% interval above zero, and
                    the bets landing at least as often as the gate's final
                    chance less two standard errors
  not value         landing short of the final chance by more than two
                    standard errors, or the whole return interval below zero
  consistent with value, not proven
                    anything else
  too few to judge  fewer than 100 bets, or bets from fewer than 10 matches
Errors are clustered by match.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import asdict
from typing import Any, NamedTuple

import numpy as np
import pandas as pd

from backtest import score
from backtest.prices.join import bet_kind
from fairprice.gate import GateConstants, one_sided_reference, verdict
from fairprice.settlement import RuleEntry, lookup_rule

COMPETITION = "premier_league"
SHIPPED_MODEL = "new"
PREREGISTERED_GATE = GateConstants(
    market_weight=0.9, threshold=0.03, anchor_power=1.07, min_other_books=3, verify_gap=0.10
)
OWNER_BOOKS = ("Bet365", "Sky Bet", "Paddy Power")
LINE_KEY = ["match_id", "player", "stat", "line"]
PRICE_COLUMNS = [*LINE_KEY, "book", "price"]
CHANCE_COLUMNS = ["match_id", "player", "stat", "kind", "line", "p", "hit", "started"]
JUDGED, TOO_FEW_BOOKS, NO_LINE = "judged", "too few other books", "line not priced"
VALUE_SHOWN = "value shown"
CONSISTENT = "consistent with value, not proven"
NOT_VALUE = "not value"
TOO_FEW_BETS = "too few to judge"
MIN_BETS = 100
MIN_MATCHES = 10
Z_95 = 1.96
LANDED_SE = 2.0
VERDICT_KEYS = (
    "label",
    "n",
    "matches",
    "final",
    "landed",
    "landed_se",
    "return_per_pound",
    "return_low",
    "return_high",
)
JUDGED_COLUMNS = [
    *LINE_KEY,
    "book",
    "price",
    "kind",
    "status",
    "model",
    "market",
    "final",
    "edge",
    "passes",
    "other_books",
    "hit",
    "check",
]


class Chance(NamedTuple):
    p: float
    hit: int


ChanceKey = tuple[Any, Any, str, str, float]


def _require(frame: pd.DataFrame, columns: Sequence[str], what: str) -> None:
    missing = [column for column in columns if column not in frame]
    if missing:
        raise ValueError(f"{what} rows are missing {missing}")
    if frame[[c for c in columns if c in LINE_KEY]].isna().any().any():
        raise ValueError(f"{what} rows have an empty match, player, stat or line")


def _validated(prices: pd.DataFrame) -> pd.DataFrame:
    _require(prices, PRICE_COLUMNS, "price")
    price = pd.to_numeric(prices["price"], errors="coerce")
    if not (np.isfinite(price) & (price > 1.0)).all():
        raise ValueError("every price must be a decimal price above 1")
    prices = prices.assign(price=price, line=prices["line"].astype(float))
    if prices.duplicated(PRICE_COLUMNS[:-1]).any():
        raise ValueError("a bookmaker prices the same player, stat and line more than once")
    return prices


def _starters(chances: pd.DataFrame) -> pd.DataFrame:
    _require(chances, CHANCE_COLUMNS, "fair chance")
    if "model" in chances:
        chances = chances[chances["model"] == SHIPPED_MODEL]
    started = chances["started"]
    if not started.isin([True, False]).all():
        raise ValueError("'started' must be true or false on every row")
    starters = chances[started.astype(bool)].assign(line=lambda t: t["line"].astype(float))
    if starters.duplicated(CHANCE_COLUMNS[:5]).any():
        raise ValueError(
            "a fair chance appears more than once for one player, stat, count and line"
        )
    return starters


def _chance_index(chances: pd.DataFrame) -> dict[ChanceKey, Chance]:
    return {
        (row.match_id, row.player, row.stat, row.kind, row.line): Chance(float(row.p), int(row.hit))
        for row in _starters(chances).itertuples(index=False)
    }


def _kinds(stat: str, rules: Sequence[RuleEntry], competition: str) -> dict[str, str]:
    """Which count settles a starter's bet at each of the owner's books."""
    kinds = {}
    for book in OWNER_BOOKS:
        rule, _ = lookup_rule(book, competition, stat, rules)
        kind = bet_kind(rule, started=True)
        if kind is None:  # a starter's bet always stands; kept for safety
            raise ValueError(f"{book} would void a starter's {stat} bet")
        kinds[book] = kind
    return kinds


def _candidates(
    book: str,
    key: tuple[Any, Any, str, float],
    books: Mapping[str, float],
    own: Chance,
    kinds: Mapping[str, str],
    chance_of: Mapping[ChanceKey, Chance],
) -> list[tuple[float, float]]:
    match_id, player, stat, line = key
    out = []
    for other, price in books.items():
        if other == book:
            continue
        if other not in kinds:
            out.append((price, 1.0))
            continue
        theirs = chance_of.get((match_id, player, stat, kinds[other], line))
        if theirs is not None and theirs.p > 0 and own.p > 0:
            out.append((price, own.p / theirs.p))
    return out


def _judge_book(
    book: str,
    key: tuple[Any, Any, str, float],
    books: Mapping[str, float],
    kinds: Mapping[str, str],
    chance_of: Mapping[ChanceKey, Chance],
    gate: GateConstants,
) -> dict[str, Any]:
    match_id, player, stat, line = key
    price, kind = books[book], kinds[book]
    base = dict(zip(LINE_KEY, key, strict=True)) | {"book": book, "price": price, "kind": kind}
    own = chance_of.get((match_id, player, stat, kind, line))
    if own is None:
        return base | {"status": NO_LINE, "passes": False}
    reference = one_sided_reference(_candidates(book, key, books, own, kinds, chance_of), gate)
    found = verdict(price, own.p, reference, gate)
    return base | {
        "status": JUDGED if "edge" in found else TOO_FEW_BOOKS,
        "model": own.p,
        "market": found.get("market_chance"),
        "final": found.get("final_chance"),
        "edge": found.get("edge"),
        "passes": bool(found["passes"]),
        "check": bool(found.get("check", False)),
        "other_books": found["other_books"],
        "hit": own.hit,
    }


def judge(
    prices: pd.DataFrame,
    chances: pd.DataFrame,
    rules: Sequence[RuleEntry],
    gate: GateConstants,
    competition: str = COMPETITION,
) -> pd.DataFrame:
    """Every owner-book price on a starter, put through the gate."""
    prices = _validated(prices)
    chance_of = _chance_index(chances)
    starters = {(key[0], key[1]) for key in chance_of}
    kinds_by_stat: dict[str, dict[str, str]] = {}
    rows = []
    for key, group in prices.groupby(LINE_KEY, sort=True):
        if (key[0], key[1]) not in starters:
            continue
        stat = str(key[2])
        if stat not in kinds_by_stat:
            kinds_by_stat[stat] = _kinds(stat, rules, competition)
        kinds = kinds_by_stat[stat]
        books = dict(zip(group["book"], group["price"], strict=True))
        line_key = (key[0], key[1], stat, float(key[3]))
        rows += [
            _judge_book(book, line_key, books, kinds, chance_of, gate)
            for book in OWNER_BOOKS
            if book in books
        ]
    return pd.DataFrame(rows, columns=JUDGED_COLUMNS)


def one_per_line(judged: pd.DataFrame) -> pd.DataFrame:
    """The owner's best price on each line, chosen on price alone; dropped if it was not judged.

    A tie goes to the first book alphabetically.
    """
    ordered = judged.sort_values(["price", "book"], ascending=[False, True], kind="stable")
    best = ordered.drop_duplicates(LINE_KEY)
    return best[best["status"] == JUDGED].sort_values(LINE_KEY).reset_index(drop=True)


def _label(n: int, matches: int, landed_ok: bool, low: float, high: float, mean: float) -> str:
    if n < MIN_BETS or matches < MIN_MATCHES:
        return TOO_FEW_BETS
    if not landed_ok or high < 0:
        return NOT_VALUE
    if mean > 0 and low > 0:
        return VALUE_SHOWN
    return CONSISTENT


def verdict_of(bets: pd.DataFrame) -> dict[str, Any]:
    """The pre-registered verdict over the bets the gate passed."""
    passed = bets[bets["passes"].astype(bool)]
    if passed.empty:
        return dict.fromkeys(VERDICT_KEYS, None) | {"label": TOO_FEW_BETS, "n": 0, "matches": 0}
    groups = passed["match_id"].to_numpy()
    hit, final = passed["hit"].to_numpy(float), passed["final"].to_numpy(float)
    returned = hit * passed["price"].to_numpy(float) - 1.0
    hit_se = score.clustered_se(hit - final, groups)
    return_se = score.clustered_se(returned, groups)
    mean = float(returned.mean())
    low, high = mean - Z_95 * return_se, mean + Z_95 * return_se
    landed_ok = bool(hit.mean() >= final.mean() - LANDED_SE * hit_se)
    matches = int(len(np.unique(groups)))
    return {
        "label": _label(len(passed), matches, landed_ok, low, high, mean),
        "n": len(passed),
        "matches": matches,
        "final": float(final.mean()),
        "landed": float(hit.mean()),
        "landed_se": float(hit_se),
        "return_per_pound": mean,
        "return_low": float(low),
        "return_high": float(high),
    }


def run(
    prices: pd.DataFrame,
    chances: pd.DataFrame,
    rules: Sequence[RuleEntry],
    competition: str = COMPETITION,
) -> dict[str, Any]:
    """The test itself: one snapshot's prices to the verdict, with the pinned gate.

    The gate is not an argument, so the test cannot be re-run with settings
    chosen after the results were seen; the output says which gate was used.
    """
    bets = one_per_line(judge(prices, chances, rules, PREREGISTERED_GATE, competition))
    return {**verdict_of(bets), "lines": len(bets), "gate": asdict(PREREGISTERED_GATE)}
