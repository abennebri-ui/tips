"""Rank getOutliers rows by what the market alone says, before any pricing.

    python -m fairprice.candidates < outliers.json
    python -m fairprice.candidates --top 20 --pretty < outliers.json

Input is the rows of one or more getOutliers pages: a list of rows, one page
({"data": [...]}) or a list of pages. Each line is judged at the best price
among the owner's books, against every other book the row lists, with the
shipped gate's anchor power and threshold. The model is left out here: this
is a pre-screen, and a candidate still has to pass the full pricing command.

Measured in the season test (reports/Wider search.md, section 9): this
market-only screen kept about 93% of the bets the full gate passed, and about
80% of what it kept went on to pass.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, TextIO

from fairprice.cli import EXPECTED_ERRORS
from fairprice.constants import load
from fairprice.gate import MAX_PRICE, MIN_PRICE, GateConstants, one_sided_reference
from fairprice.price import DEFAULT_BOOKMAKERS
from fairprice.request import half_line, number

__all__ = ["main", "rows_of", "run", "screen", "Screen"]

# The player stats getOutliers carries that the season test covered. Cards
# were tested too, but getOutliers has no card market.
SCOPED_STATS = {
    "shots": "shots",
    "shotsOnTarget": "shots on target",
    "fouls": "fouls committed",
    "foulsWon": "fouls won",
}
OVER = "over"
DEFAULT_TOP = 15
SAME_RULE = 1.0  # other books' prices taken to settle as the judged book's do
EDGE_DECIMALS = 4  # as the gate rounds before comparing with the threshold
NOTE = (
    "ranked by the market alone: price each candidate with the pricing command "
    "before calling it a bet"
)
REQUIRED_TEXT = ("playerName", "homeTeam", "awayTeam", "marketKey", "marketType")

Row = Mapping[str, Any]
Candidate = Mapping[str, Any]


@dataclass(frozen=True)
class Screen:
    candidates: tuple[Candidate, ...]
    dropped: Mapping[str, int]
    rows_read: int


def rows_of(payload: Any) -> list[Row]:
    """The rows in a list of rows, one page, or a list of pages."""
    if isinstance(payload, Mapping) and "data" in payload:
        return rows_of([payload])
    if not isinstance(payload, list):
        raise ValueError("the input must be a list of rows, a page or a list of pages")
    found: list[Row] = []
    for position, item in enumerate(payload, start=1):
        if not isinstance(item, Mapping):
            raise ValueError(f"row {position} is not an object")
        if "data" not in item:
            found.append(item)
            continue
        if not isinstance(item["data"], list):
            raise ValueError(f"page {position} has no list of rows under 'data'")
        found.extend(_object(entry, f"page {position} has a row that") for entry in item["data"])
    return found


def _object(entry: Any, what: str) -> Mapping[str, Any]:
    if not isinstance(entry, Mapping):
        raise ValueError(f"{what} is not an object")
    return entry


def _owner_name(name: str, books: Sequence[str]) -> str:
    """The owner's spelling of a book's name, whatever the case it came in."""
    return next((book for book in books if book.casefold() == name.casefold()), name)


def _prices(row: Row, where: str, books: Sequence[str]) -> dict[str, float]:
    listed = row.get("bookmakers")
    if not isinstance(listed, list):
        raise ValueError(f"{where}: 'bookmakers' must be a list")
    prices: dict[str, float] = {}
    for entry in listed:
        name = _object(entry, f"{where}: a bookmaker entry").get("bookmaker")
        if not isinstance(name, str) or not name:
            raise ValueError(f"{where}: a bookmaker has no name")
        name = _owner_name(name, books)
        if name in prices:
            raise ValueError(f"{where}: {name} is listed twice")
        prices[name] = number(entry.get("odd"), f"{where} {name} odd", MIN_PRICE, MAX_PRICE)
    return prices


def _out_of_scope(row: Row, where: str) -> str | None:
    for key in REQUIRED_TEXT:
        if not isinstance(row.get(key), str) or not row[key]:
            raise ValueError(f"{where}: '{key}' must be text")
    if row["marketType"].casefold() != OVER:
        return "not an over"
    if row["marketKey"] not in SCOPED_STATS:
        return "stat not in scope"
    return None


def _judged_book(prices: Mapping[str, float], books: Sequence[str]) -> str | None:
    """The owner's book with the best price; a tie goes to the first in ``books``.

    The other owner books stay in the reference, so a tie never passes.
    """
    owned = [book for book in books if book in prices]
    return max(owned, key=lambda book: prices[book]) if owned else None


def _judge(
    row: Row, prices: Mapping[str, float], line: float, book: str, gate: GateConstants
) -> Candidate | str:
    price = prices[book]
    others = [(p, SAME_RULE) for name, p in prices.items() if name != book]
    reference = one_sided_reference(others, gate)
    if reference.chance is None or reference.next_best is None:
        return f"fewer than {gate.min_other_books} other books"
    edge = round(price * reference.chance - 1.0, EDGE_DECIMALS)
    if edge < gate.threshold:
        return "edge under the threshold"
    return MappingProxyType(
        {
            "player": row["playerName"],
            "match": f"{row['homeTeam']} v {row['awayTeam']}",
            "stat": row["marketKey"],
            "market": SCOPED_STATS[row["marketKey"]],
            "line": line,
            "side": OVER,
            "book": book,
            "price": price,
            "other_books": reference.books,
            "market_chance": round(reference.chance, EDGE_DECIMALS),
            "market_edge": edge,
            "next_best_elsewhere": round(reference.next_best, EDGE_DECIMALS),
            "check": bool(price / reference.next_best - 1.0 >= gate.verify_gap),
        }
    )


def _screen_row(row: Row, where: str, gate: GateConstants, books: Sequence[str]) -> Candidate | str:
    """A candidate, or why the row was dropped; scope is read before prices."""
    reason = _out_of_scope(row, where)
    if reason:
        return reason
    prices = _prices(row, where, books)
    line = half_line(row.get("line"), f"{where} line")
    book = _judged_book(prices, books)
    if book is None:
        return f"no price at {', '.join(books[:-1])} or {books[-1]}"
    return _judge(row, prices, line, book, gate)


def _line_key(row: Row) -> tuple[str, ...]:
    player = str(row.get("playerId") or row["playerName"])
    return (player, row["homeTeam"], row["awayTeam"], row["marketKey"], str(row["line"]))


def _ranked(kept: Sequence[Candidate]) -> tuple[Candidate, ...]:
    """Best edge first; on a tie the shorter price, then the name."""
    order = sorted(kept, key=lambda c: (-c["market_edge"], c["price"], c["player"]))
    return tuple(MappingProxyType({"rank": i, **c}) for i, c in enumerate(order, start=1))


def screen(
    rows: Sequence[Row], gate: GateConstants, books: Sequence[str] = DEFAULT_BOOKMAKERS
) -> Screen:
    """Every row judged; one candidate per line (the best edge), the rest counted."""
    best: dict[tuple[str, ...], Candidate] = {}
    dropped: dict[str, int] = {}
    for position, row in enumerate(rows, start=1):
        outcome = _screen_row(row, f"row {position}", gate, books)
        if isinstance(outcome, str):
            dropped[outcome] = dropped.get(outcome, 0) + 1
            continue
        key = _line_key(row)
        if key in best:
            dropped["line seen twice"] = dropped.get("line seen twice", 0) + 1
            if outcome["market_edge"] <= best[key]["market_edge"]:
                continue
        best = {**best, key: outcome}
    return Screen(_ranked(list(best.values())), MappingProxyType(dropped), len(rows))


def _failure(message: str) -> tuple[dict[str, Any], int]:
    return {"ok": False, "data": None, "error": message}, 1


def _gate() -> GateConstants:
    gate = load().gate
    if gate is None:
        raise ValueError("the constants file has no gate settings")
    return gate


def run(text: str, top: int) -> tuple[dict[str, Any], int]:
    """Screen the rows in ``text``; returns the reply and the exit status."""
    try:
        payload = json.loads(text)
    except (json.JSONDecodeError, RecursionError) as error:
        return _failure(f"input is not valid JSON: {error}")
    try:
        gate = _gate()
        found = screen(rows_of(payload), gate)
    except EXPECTED_ERRORS as error:
        return _failure(f"{type(error).__name__}: {error}")
    data = {
        "rows_read": found.rows_read,
        "passing": len(found.candidates),
        "marked_check": sum(1 for c in found.candidates if c["check"]),
        "candidates": [dict(c) for c in found.candidates[:top]],
        "dropped": dict(found.dropped),
        "gate": {"threshold": gate.threshold, "anchor_power": gate.anchor_power},
        "note": NOTE,
    }
    return {"ok": True, "data": data, "error": None}, 0


def _positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def main(
    argv: Sequence[str] | None = None, stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout
) -> int:
    parser = argparse.ArgumentParser(description="Rank getOutliers rows by the market alone.")
    parser.add_argument("--top", type=_positive, default=DEFAULT_TOP, help="how many to list")
    parser.add_argument("--pretty", action="store_true", help="indent the reply")
    args = parser.parse_args(argv)
    reply, status = run(stdin.read(), args.top)
    json.dump(reply, stdout, indent=1 if args.pretty else None)
    stdout.write("\n")
    return status


if __name__ == "__main__":
    sys.exit(main())
