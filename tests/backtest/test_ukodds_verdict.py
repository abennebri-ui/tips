"""Running the stand-clear test over pulled snapshots."""

from __future__ import annotations

import json
from datetime import UTC, datetime

import pandas as pd
import pytest

from backtest.ukodds import pull, verdict
from backtest.ukodds.client import Client, Response, Settings
from fairprice.settlement import Rule, RuleEntry

pytestmark = pytest.mark.unit

KICK_OFF = datetime(2026, 12, 6, 14, 0, tzinfo=UTC)
RULES = tuple(
    RuleEntry(book, "*", "*", Rule.CARRY_OVER_MUST_START, "test")
    for book in ("Bet365", "Sky Bet", "Paddy Power")
)


def _snapshot(captured: str) -> str:
    books = {"Bet365": 2.4, "Coral": 2.0, "Unibet": 1.9, "BetVictor": 1.8}
    sels = [
        {
            "selection_name": "Thierno Barry Over 1.5",
            "line": "1.5",
            "odds": odds,
            "bookmaker_name": book,
            "bookmaker_type": "sportsbook",
        }
        for book, odds in books.items()
    ]
    return json.dumps(
        {
            "resolved_captured_at": captured,
            "snapshot": {
                "event_id": "E1",
                "event_title": "Everton v Fulham",
                "kickoff_utc": "2026-12-06T14:00:00Z",
                "markets": [{"market_name": "Player Shots", "selections": sels}],
            },
        }
    )


FPL = (
    pd.DataFrame({"match_id": ["m1"], "home_code": [11], "away_code": [54]}),
    pd.DataFrame({"match_id": ["m1"], "player": [101], "started": [True]}),
    pd.DataFrame({"player": [101], "full": ["thierno barry"], "web": ["barry"]}),
)
CHANCES = pd.DataFrame(
    [
        {
            "match_id": "m1",
            "player": 101,
            "stat": "shots",
            "kind": kind,
            "line": 1.5,
            "p": 0.45,
            "hit": 1,
            "started": True,
        }
        for kind in ("own", "carry")
    ]
)


def _api(tmp_path, captured: str) -> Client:
    answers = iter([Response(200, _snapshot(captured))])
    api = Client(Settings(root=tmp_path, budget=10), transport=lambda *a: next(answers))
    call = pull.plan([pull.Event("E1", KICK_OFF)], offsets=(40 / 60,))[0]
    api.get(call.path, call.params, call.cost)
    return api


def test_a_snapshot_that_stands_for_its_offset_is_linked_and_judged(tmp_path) -> None:
    api = _api(tmp_path, "2026-12-06T13:19:47Z")

    rows, tally = verdict.load_offset(api, [pull.Event("E1", KICK_OFF)], 40 / 60, FPL)
    result = verdict.offset_result(rows, CHANCES, RULES)

    assert tally == {
        "planned": 1,
        "not pulled": 0,
        "too stale": 0,
        "used": 1,
        "names not matched": 0,
        "price rows": 4,
    }
    assert result["verdict"]["n"] == 1 and result["verdict"]["label"] == "too few to judge"
    assert result["passed bets come from"]["by book"] == {"Bet365": 1}
    assert result["exploratory"]["label"].startswith("exploratory")


def test_a_stale_snapshot_is_counted_and_left_out(tmp_path) -> None:
    api = _api(tmp_path, "2026-12-06T12:29:00Z")

    rows, tally = verdict.load_offset(api, [pull.Event("E1", KICK_OFF)], 40 / 60, FPL)

    assert rows.empty and tally["too stale"] == 1 and tally["used"] == 0


def test_a_snapshot_never_pulled_is_counted(tmp_path) -> None:
    api = Client(Settings(root=tmp_path, budget=10))

    _, tally = verdict.load_offset(api, [pull.Event("E1", KICK_OFF)], 3.0, FPL)

    assert tally["not pulled"] == 1


def test_no_rows_still_gives_a_verdict() -> None:
    assert verdict.offset_result(pd.DataFrame(), CHANCES, RULES)["verdict"]["n"] == 0


def test_the_feed_check_reads_every_offset_on_disk(tmp_path) -> None:
    api = _api(tmp_path, "2026-12-06T13:19:47Z")
    archive = pd.DataFrame(
        {
            "match": ["everton-v-fulham.0abc"],
            "team": ["Everton"],
            "stat": ["shots"],
            "line": [1.5],
            "player": ["Thierno Barry"],
            "bet365": [2.4],
            "sky_bet": [None],
            "paddy_power": [None],
            "other": [2.4],
            "other_book": ["Bet365"],
        }
    )

    table = verdict.feed_check(api, [pull.Event("E1", KICK_OFF)], archive)

    assert table == [
        {
            "offset": "40 minutes",
            "book": "Bet365",
            "archive prices": 1,
            "compared": 1,
            "agree": 1,
            "share": 1.0,
        }
    ]


def test_nothing_on_disk_gives_an_empty_feed_check(tmp_path) -> None:
    api = Client(Settings(root=tmp_path, budget=10))

    assert verdict.feed_check(api, [pull.Event("E1", KICK_OFF)], pd.DataFrame()) == []
