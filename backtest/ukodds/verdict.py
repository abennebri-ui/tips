"""Run the pre-registered stand-clear test on the pulled Premier League snapshots.

    python -m backtest.ukodds.verdict

For each offset: every planned snapshot on disk is read, kept only if it
stands for its offset (``pull.counts``), turned into price rows and linked to
FPL outcomes; then ``stand_clear.run`` gives the verdict with the pinned gate.
Writes ``reports/backtest/stand_clear.json``: counts and summaries only, no
vendor prices. The exploratory section (other thresholds, by stat) is labelled
so and decides nothing.
"""

from __future__ import annotations

import argparse
import json
import logging
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

import pandas as pd

from backtest import stand_clear
from backtest.data.fpl import load_matches, load_names, load_player_matches
from backtest.prices.names import roster_names
from backtest.ukodds import feedcheck, link, pull
from backtest.ukodds.client import Client, Settings, read
from fairprice.constants import parse
from fairprice.settlement import RuleEntry

LOG = logging.getLogger("backtest.ukodds.verdict")
Rules = tuple[RuleEntry, ...]
SEASON = 2027
FIRST_DAY, LAST_DAY = "2026-08-14", "2026-12-08"
EXPLORATORY_THRESHOLDS = (0.02, 0.05)
CONSTANTS = Path("skills/statshub-value-finder/scripts/fairprice/constants.json")
CHANCES = Path("backtest/results/players_shipped_new.pkl")
OUT = Path("reports/backtest/stand_clear.json")
ARCHIVE = Path("backtest/prices/archive")


def snapshots(
    api: Client, events: list[pull.Event], hours: float
) -> Iterator[tuple[pull.Event, dict[str, Any] | None]]:
    """Each event with its saved snapshot for this offset, or None if it was never pulled."""
    for event in events:
        call = pull.plan([event], offsets=(hours,))[0]
        body = api.saved(call.path, call.params)
        yield event, None if body is None else read(body)


def load_offset(
    api: Client, events: list[pull.Event], hours: float, fpl: tuple[pd.DataFrame, ...]
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Linked price rows for one offset, with what was left out and why."""
    tally = {"planned": len(events), "not pulled": 0, "too stale": 0, "used": 0}
    unmatched: set[str] = set()
    frames = []
    for event, doc in snapshots(api, events, hours):
        if doc is None:
            tally["not pulled"] += 1
            continue
        captured = pd.Timestamp(doc["resolved_captured_at"]).to_pydatetime()
        if not pull.counts(hours, event.kick_off, captured):
            tally["too stale"] += 1
            continue
        linked, missed = link.link(link.snapshot_prices(doc), *fpl)
        frames.append(linked)
        unmatched |= set(missed)
        tally["used"] += 1
    rows = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    return rows, {**tally, "names not matched": len(unmatched), "price rows": len(rows)}


def _label(hours: float) -> str:
    return f"{round(hours * 60)} minutes" if hours < 1 else f"{hours:g} hours"


def feed_check(
    api: Client, events: list[pull.Event], archive: pd.DataFrame
) -> list[dict[str, Any]]:
    """The feed at every offset against the StatsHub archive; no staleness rule, to date it."""
    frames = [
        link.snapshot_prices(doc).assign(offset=_label(hours))
        for hours in pull.OFFSETS
        for _, doc in snapshots(api, events, hours)
        if doc is not None
    ]
    if not frames:
        return []
    table = feedcheck.agreement(archive, pd.concat(frames, ignore_index=True))
    return [dict(row) for row in table.to_dict("records")]


def _where(bets: pd.DataFrame) -> dict[str, Any]:
    passed = bets[bets["passes"].astype(bool)]
    return {
        "by book": passed["book"].value_counts().to_dict(),
        "by stat": passed["stat"].value_counts().to_dict(),
    }


def _exploratory(
    judged: pd.DataFrame, prices: pd.DataFrame, chances: pd.DataFrame, rules: Rules
) -> dict[str, Any]:
    out: dict[str, Any] = {"label": "exploratory: decides nothing"}
    for threshold in EXPLORATORY_THRESHOLDS:
        gate = replace(stand_clear.PREREGISTERED_GATE, threshold=threshold)
        bets = stand_clear.one_per_line(stand_clear.judge(prices, chances, rules, gate))
        out[f"threshold {threshold:.0%}"] = stand_clear.verdict_of(bets)
    bets = stand_clear.one_per_line(judged)
    flagged = bets["check"].fillna(False).astype(bool)
    out["at 3%, by the skill's check flag (10% or more above the next best book)"] = {
        "flagged": stand_clear.verdict_of(bets[flagged]),
        "not flagged": stand_clear.verdict_of(bets[~flagged]),
    }
    out["by stat at 3%"] = {
        stat: stand_clear.verdict_of(group) for stat, group in bets.groupby("stat")
    }
    return out


def _stand_clear_rates(judged: pd.DataFrame) -> dict[str, Any]:
    """How often each owner book's price is above the fair price the other books imply."""
    usable = judged[judged["status"] == stand_clear.JUDGED]
    clear = usable["price"] * usable["market"] > 1.0
    return {
        book: {
            "lines": int(len(group)),
            "share priced above the market chance": round(float(clear[group.index].mean()), 4),
        }
        for book, group in usable.groupby("book")
    }


def offset_result(rows: pd.DataFrame, chances: pd.DataFrame, rules: Rules) -> dict[str, Any]:
    if rows.empty:
        return {"verdict": stand_clear.verdict_of(pd.DataFrame(columns=["passes"]))}
    prices = rows[stand_clear.PRICE_COLUMNS]
    gate = stand_clear.PREREGISTERED_GATE
    judged = stand_clear.judge(prices, chances, rules, gate)
    bets = stand_clear.one_per_line(judged)
    return {
        "verdict": stand_clear.run(prices, chances, rules),
        "judged by status": judged["status"].value_counts().to_dict(),
        "passed bets come from": _where(bets),
        "stand-clear rates": _stand_clear_rates(judged),
        "exploratory": _exploratory(judged, prices, chances, rules),
    }


def _fpl(root: Path) -> tuple[pd.DataFrame, ...]:
    matches = load_matches(root, SEASON)
    played = load_player_matches(root, SEASON)[["match_id", "player", "started"]]
    return matches, played, roster_names(load_names(root, SEASON))


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/ukodds"))
    parser.add_argument("--fpl", type=Path, default=Path("data/fplci"))
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    api = Client(Settings(root=args.root))
    events = pull.events(api, FIRST_DAY, LAST_DAY)
    fpl = _fpl(args.fpl)
    chances = pd.read_pickle(CHANCES)
    chances = chances[chances["season"] == SEASON]
    rules = parse(json.loads(CONSTANTS.read_text(encoding="utf-8"))).rules
    result: dict[str, Any] = {"requests spent so far": api.used, "offsets": {}}
    for hours in pull.OFFSETS:
        rows, tally = load_offset(api, events, hours, fpl)
        result["offsets"][_label(hours)] = {
            "snapshots": tally,
            **offset_result(rows, chances, rules),
        }
    archive = pd.concat(pd.read_csv(f) for f in sorted(ARCHIVE.glob("*.csv")))
    result["feed check"] = feed_check(api, events, archive)
    args.out.write_text(json.dumps(result, indent=1, default=str) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
