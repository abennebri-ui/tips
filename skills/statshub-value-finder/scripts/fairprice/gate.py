"""The one test a price has to pass to be a bet.

    final chance = weight x market chance + (1 - weight) x model chance
    a bet passes when price x final chance - 1 reaches the threshold

The market chance is what the other bookmakers say. For an over-only price it
is the best price elsewhere with the margin taken off as a power (measured
against results); for a market quoted both ways it is the consensus with the
margin divided out. A price cannot be judged against itself, so the bookmaker
being judged is left out of its own reference, and with too few other
bookmakers there is no market chance and no bet.

Where two of the owner's bookmakers settle the same market differently, the
other one's price has its margin taken off first and the chance is then
converted by the ratio of the model's chances under the two rules.

The reference leaves the judged bookmaker out, while the power was measured on
the best price with every bookmaker in; the reference is therefore a touch
lower than the price the power was fitted to, which leans against the bet.
"""

from __future__ import annotations

import math
from collections.abc import Collection, Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from fairprice.devig import multiplicative
from fairprice.request import half_line, mapping, need, number, rows, whole
from fairprice.settlement import Rule

OVER, UNDER = "over", "under"
SIDES = (OVER, UNDER)
OTHERS = "others"
CONSENSUS = "consensus"
STARTER = "starter"
MIN_PRICE, MAX_PRICE = 1.001, 1001.0
PENCE = 100
NEEDS_LINEUP = "stands once he plays any part: no bet until he is confirmed in the starting XI"
ASSUMES = "prices listed under 'others' are taken to settle as the judged bookmaker's do"

Verdict = dict[str, Any]


@dataclass(frozen=True)
class GateConstants:
    market_weight: float
    threshold: float
    anchor_power: float
    min_other_books: int
    verify_gap: float


@dataclass(frozen=True)
class Reference:
    """What the rest of the market says about one side of one line."""

    chance: float | None
    books: int
    next_best: float | None = None


def one_sided_chance(price: float, power: float) -> float:
    """The chance behind an over-only price once the margin is taken off as a power."""
    return float(min(1.0, (1.0 / price) ** power))


def final_chance(market: float, model: float, weight: float) -> float:
    return weight * market + (1.0 - weight) * model


def _round(value: float) -> float:
    return round(float(value), 4)


def _price(value: Any, where: str) -> float:
    return number(value, where, MIN_PRICE, MAX_PRICE)


def _at_or_better(final: float, threshold: float) -> float:
    """The lowest price that still clears the threshold, rounded up to a penny."""
    return math.ceil((1.0 + threshold) / final * PENCE - 1e-9) / PENCE


def verdict(price: float, model: float, reference: Reference, gate: GateConstants) -> Verdict:
    """Judge one price: the chances behind it, the edge, and whether it passes."""
    out: Verdict = {
        "price": price,
        "model_chance": _round(model),
        "other_books": reference.books,
    }
    if reference.chance is None:
        reason = (
            f"{reference.books} other bookmakers price this; "
            f"{gate.min_other_books} are needed for a market chance"
        )
        return {**out, "passes": False, "reason": reason}
    final = final_chance(reference.chance, model, gate.market_weight)
    out = {**out, "market_chance": _round(reference.chance), "final_chance": _round(final)}
    if final <= 0:
        return {**out, "passes": False, "reason": "the final chance is zero"}
    edge = _round(price * final - 1.0)
    out = {
        **out,
        "edge": edge,
        "bet_at_or_better": _at_or_better(final, gate.threshold),
        "passes": bool(edge >= gate.threshold),
    }
    if reference.next_best is None:
        return out
    gap = price / reference.next_best - 1.0
    if gap < gate.verify_gap:
        return {**out, "next_best_elsewhere": _round(reference.next_best)}
    check = (
        f"{gap:.0%} above the next best price: confirm the price on screen, "
        "the line and the settlement rule before betting"
    )
    return {**out, "next_best_elsewhere": _round(reference.next_best), "check": check}


def _one_sided_reference(
    candidates: Sequence[tuple[float, float]], gate: GateConstants
) -> Reference:
    """Reference from other books' prices, each with the ratio that converts its rule."""
    if not candidates or len(candidates) < gate.min_other_books:
        return Reference(None, len(candidates))
    chance = min(
        min(1.0, one_sided_chance(price, gate.anchor_power) * ratio) for price, ratio in candidates
    )
    like_for_like = min(min(1.0, ratio / price) for price, ratio in candidates)
    return Reference(chance, len(candidates), 1.0 / like_for_like)


def _entry_prices(
    entry: Mapping[str, Any], known: Collection[str] | None, where: str
) -> tuple[dict[str, float], list[float]]:
    """Every price in one line's entry, checked: the named bookmakers' and the others'."""
    named = [book for book in entry if book != OTHERS]
    if known is not None:
        for book in named:
            if book not in known:
                raise ValueError(f"{where}: {book!r} is not among the bookmakers priced")
    books = {book: _price(entry[book], f"{where}.{book}") for book in named}
    listed = rows(entry.get(OTHERS, []), f"{where}.{OTHERS}")
    return books, [_price(value, f"{where}.{OTHERS}") for value in listed]


def _line_key(raw: Any, where: str) -> str:
    try:
        value = float(raw)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{where}: {raw!r} is not a line") from error
    return str(half_line(value, where))


def _entries(market: Any, where: str) -> dict[str, Mapping[str, Any]]:
    """The market block by line, each line written the one way the prices use."""
    out: dict[str, Mapping[str, Any]] = {}
    for raw_line, raw_entry in mapping(market, where).items():
        line = _line_key(raw_line, where)
        if line in out:
            raise ValueError(f"{where}: line {line} is given more than once")
        out[line] = mapping(raw_entry, f"{where}.{line}")
    return out


def _model_chance(table: Mapping[str, Any], line: str, where: str) -> float:
    if line not in table:
        raise ValueError(f"{where}: line {line} has a market price but was not priced; add it")
    return float(table[line]["p_over"])


def _player_book(
    book: str,
    line: str,
    books: Mapping[str, float],
    others: Sequence[float],
    priced: Mapping[str, Any],
    status: str,
    gate: GateConstants,
) -> Verdict:
    by_bookmaker, price = priced["by_bookmaker"], books[book]
    rule = by_bookmaker[book]["rule"]
    table = priced["prices"][rule]
    if isinstance(table, str):
        return {"price": price, "passes": False, "reason": table}
    if status != STARTER and not Rule(rule).needs_start:
        return {"price": price, "passes": False, "reason": NEEDS_LINEUP}
    model = float(table[line]["p_over"])
    candidates = [(other, 1.0) for other in others]
    for name, their_price in books.items():
        theirs = priced["prices"][by_bookmaker[name]["rule"]]
        if name == book or isinstance(theirs, str):
            continue
        their_model = float(theirs[line]["p_over"])
        if model > 0 and their_model > 0:
            candidates.append((their_price, model / their_model))
    return verdict(price, model, _one_sided_reference(candidates, gate), gate)


def _check_priced(priced: Mapping[str, Any], line: str, where: str) -> None:
    for table in priced["prices"].values():
        if not isinstance(table, str):
            _model_chance(table, line, where)


def judge_player_stat(
    market: Any, priced: Mapping[str, Any], status: str, gate: GateConstants, where: str
) -> dict[str, dict[str, dict[str, Verdict]]]:
    """Verdicts for one player stat: line -> "over" -> bookmaker."""
    out: dict[str, dict[str, dict[str, Verdict]]] = {}
    for line, entry in _entries(market, where).items():
        _check_priced(priced, line, f"{where}.{line}")
        books, others = _entry_prices(entry, priced["by_bookmaker"], f"{where}.{line}")
        out[line] = {
            OVER: {
                book: _player_book(book, line, books, others, priced, status, gate)
                for book in books
            }
        }
    return out


def _two_sided(
    line: str, entry: Mapping[str, Any], p_over: float, gate: GateConstants, where: str
) -> dict[str, dict[str, Verdict]]:
    consensus = mapping(entry[CONSENSUS], f"{where}.{CONSENSUS}")
    over, under = (
        _price(need(consensus, side, f"{where}.{CONSENSUS}"), f"{where}.{CONSENSUS}.{side}")
        for side in SIDES
    )
    books = whole(need(consensus, "books", f"{where}.{CONSENSUS}"), f"{where}.{CONSENSUS}.books")
    enough = books >= gate.min_other_books + 1
    chances = dict(zip(SIDES, multiplicative([over, under]), strict=True))
    models = {OVER: p_over, UNDER: 1.0 - p_over}
    out: dict[str, dict[str, Verdict]] = {}
    for side in SIDES:
        quoted = mapping(entry.get(side, {}), f"{where}.{side}")
        reference = Reference(chances[side] if enough else None, max(books - 1, 0))
        out[side] = {
            book: verdict(_price(price, f"{where}.{side}.{book}"), models[side], reference, gate)
            for book, price in quoted.items()
        }
    return out


def _one_sided_team(
    entry: Mapping[str, Any], p_over: float, gate: GateConstants, where: str
) -> dict[str, dict[str, Verdict]]:
    books, others = _entry_prices(entry, None, where)
    verdicts = {}
    for book, price in books.items():
        elsewhere = [other for name, other in books.items() if name != book]
        reference = _one_sided_reference([(other, 1.0) for other in [*others, *elsewhere]], gate)
        verdicts[book] = verdict(price, p_over, reference, gate)
    return {OVER: verdicts}


def judge_team_stat(
    market: Any, lines: Mapping[str, Any], gate: GateConstants, where: str
) -> dict[str, dict[str, dict[str, Verdict]]]:
    """Verdicts for one team stat: line -> side -> bookmaker."""
    out = {}
    for line, entry in _entries(market, where).items():
        p_over = _model_chance(lines, line, f"{where}.{line}")
        if CONSENSUS in entry:
            out[line] = _two_sided(line, entry, p_over, gate, f"{where}.{line}")
        else:
            out[line] = _one_sided_team(entry, p_over, gate, f"{where}.{line}")
    return out


def _judged_players(
    request: Mapping[str, Any], priced: Sequence[Mapping[str, Any]], gate: GateConstants | None
) -> list[dict[str, Any]]:
    out = []
    for asked, player in zip(rows(request.get("players", []), "players"), priced, strict=True):
        stats = {}
        for stat, result in player["stats"].items():
            market = mapping(asked["stats"][stat] or {}, f"{player['name']}.{stat}").get("market")
            if not market:
                stats[stat] = result
                continue
            where = f"{player['name']}.{stat}.market"
            verdicts = judge_player_stat(market, result, player["status"], _need(gate), where)
            stats[stat] = {**result, "gate": verdicts}
        out.append({**player, "stats": stats})
    return out


def _judged_teams(
    request: Mapping[str, Any], priced: Mapping[str, Any], gate: GateConstants | None
) -> dict[str, Any]:
    out = {}
    for side, stats in priced.items():
        team = mapping(mapping(request["teams"], "teams")[side], f"teams.{side}")
        markets = mapping(team.get("market") or {}, f"teams.{side}.market")
        unknown = sorted(set(markets) - set(stats))
        if unknown:
            raise ValueError(f"teams.{side}.market has {unknown} but they were not priced")
        out[side] = {
            stat: (
                {
                    **result,
                    "gate": judge_team_stat(
                        markets[stat], result["lines"], _need(gate), f"teams.{side}.market.{stat}"
                    ),
                }
                if stat in markets
                else result
            )
            for stat, result in stats.items()
        }
    return out


def _need(gate: GateConstants | None) -> GateConstants:
    if gate is None:
        raise ValueError("the constants file has no gate settings, so no price can be judged")
    return gate


def _verdicts(data: Mapping[str, Any]) -> Iterator[tuple[dict[str, Any], Verdict]]:
    """Every verdict in the reply, each with what it is about."""
    subjects = [(player["name"], player["stats"]) for player in data["players"]]
    subjects += [(f"{side} team", stats) for side, stats in data["teams"].items()]
    for who, stats in subjects:
        for stat, result in stats.items():
            for line, sides in result.get("gate", {}).items():
                for side, books in sides.items():
                    for book, found in books.items():
                        about = {"who": who, "stat": stat, "line": line, "side": side}
                        yield {**about, "book": book}, found


def _summary(data: Mapping[str, Any], gate: GateConstants) -> dict[str, Any]:
    pairs = list(_verdicts(data))
    passed = [
        {**about, **{key: found[key] for key in ("price", "edge", "bet_at_or_better")}}
        for about, found in pairs
        if found["passes"]
    ]
    return {
        "market_weight": gate.market_weight,
        "threshold": gate.threshold,
        "anchor_power": gate.anchor_power,
        "min_other_books": gate.min_other_books,
        "assumes": ASSUMES,
        "judged": len(pairs),
        "passed_count": len(passed),
        "passed": sorted(passed, key=lambda bet: -bet["edge"]),
    }


def judge_match(
    request: Mapping[str, Any], priced: Mapping[str, Any], gate: GateConstants | None
) -> dict[str, Any]:
    """Add a verdict wherever the request gives market prices; nothing changes otherwise."""
    data = {
        **priced,
        "teams": _judged_teams(request, priced["teams"], gate),
        "players": _judged_players(request, priced["players"], gate),
    }
    if gate is None or not any(True for _ in _verdicts(data)):
        return data
    return {**data, "gate": _summary(data, gate)}
