"""The candidates command: rank getOutliers rows by the market's view alone."""

import io
import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from fairprice import candidates
from fairprice.constants import load
from fairprice.gate import GateConstants

SCRIPTS = Path(__file__).parents[2] / "skills" / "statshub-value-finder" / "scripts"
GATE = GateConstants(
    market_weight=0.9, threshold=0.03, anchor_power=1.07, min_other_books=3, verify_gap=0.10
)


def row(
    prices: dict[str, float],
    *,
    player: str = "Joshua Zirkzee",
    key: str = "shots",
    line: float = 1.5,
    side: str = "Over",
    outlier: str = "Bet365",
) -> dict[str, Any]:
    return {
        "playerId": player.lower().replace(" ", "-"),
        "playerName": player,
        "homeTeam": "Crystal Palace",
        "awayTeam": "Manchester United",
        "market": "Shots",
        "marketKey": key,
        "marketType": side,
        "line": line,
        "outlierBookmaker": outlier,
        "outlierOdds": prices.get(outlier),
        "bookmakers": [{"bookmaker": b, "odd": p} for b, p in prices.items()],
    }


def chance(price: float) -> float:
    return float((1.0 / price) ** 1.07)


@pytest.mark.unit
def test_edge_uses_the_best_other_price_as_the_market_chance() -> None:
    rows = [row({"Bet365": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1})]

    found = candidates.screen(rows, GATE)

    [top] = found.candidates
    assert top["book"] == "Bet365" and top["price"] == 3.0
    assert top["other_books"] == 3
    assert top["market_chance"] == pytest.approx(chance(2.5), abs=1e-4)
    assert top["market_edge"] == pytest.approx(3.0 * chance(2.5) - 1.0, abs=1e-4)
    assert top["next_best_elsewhere"] == 2.5
    assert top["check"] is True  # 3.0 is 20% above 2.5


@pytest.mark.unit
def test_close_to_the_next_best_price_is_not_flagged() -> None:
    rows = [row({"Bet365": 1.62, "Betfred": 1.5, "Coral": 1.4, "Ladbrokes": 1.4})]

    [top] = candidates.screen(rows, GATE).candidates

    assert top["check"] is False  # 8% above 1.5


@pytest.mark.unit
def test_below_the_threshold_is_dropped_and_counted() -> None:
    rows = [row({"Bet365": 2.0, "Betfred": 2.0, "Coral": 1.9, "Ladbrokes": 1.9})]

    found = candidates.screen(rows, GATE)

    assert found.candidates == ()
    assert found.dropped == {"edge under the threshold": 1}


@pytest.mark.unit
def test_too_few_other_books_gives_no_market_chance() -> None:
    rows = [row({"Bet365": 3.0, "Betfred": 2.0, "Coral": 2.0})]

    found = candidates.screen(rows, GATE)

    assert found.candidates == ()
    assert found.dropped == {"fewer than 3 other books": 1}


@pytest.mark.unit
def test_the_owner_best_price_is_judged_and_other_owner_books_count_as_others() -> None:
    prices = {"Bet365": 2.6, "Sky Bet": 3.3, "Paddy Power": 2.7, "Betfred": 2.4, "Coral": 2.2}
    rows = [row(prices, outlier="Bet365")]

    [top] = candidates.screen(rows, GATE).candidates

    assert top["book"] == "Sky Bet"
    assert top["other_books"] == 4
    assert top["next_best_elsewhere"] == 2.7
    assert top["market_chance"] == pytest.approx(chance(2.7), abs=1e-4)


@pytest.mark.unit
def test_rows_outside_scope_are_dropped_with_reasons() -> None:
    base = {"Bet365": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1}
    rows = [
        row(base, side="Under"),
        row(base, key="assists"),
        row({"William Hill": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1}),
    ]

    found = candidates.screen(rows, GATE)

    assert found.candidates == ()
    assert found.dropped == {
        "not an over": 1,
        "stat not in scope": 1,
        "no price at Bet365, Sky Bet or Paddy Power": 1,
    }


@pytest.mark.unit
def test_a_line_seen_twice_is_kept_once() -> None:
    first = row({"Bet365": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1})
    second = row({"Bet365": 2.8, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1})

    found = candidates.screen([first, second], GATE)

    assert len(found.candidates) == 1 and found.candidates[0]["price"] == 3.0
    assert found.dropped == {"line seen twice": 1}


@pytest.mark.unit
def test_a_better_price_seen_later_replaces_the_earlier_one() -> None:
    first = row({"Bet365": 2.8, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1})
    second = row({"Bet365": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1})

    found = candidates.screen([first, second], GATE)

    assert [c["price"] for c in found.candidates] == [3.0]
    assert found.dropped == {"line seen twice": 1}


@pytest.mark.unit
def test_the_same_line_in_another_match_is_a_separate_candidate() -> None:
    prices = {"Bet365": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1}
    other = {**row(prices), "homeTeam": "Fulham"}

    found = candidates.screen([row(prices), other], GATE)

    assert len(found.candidates) == 2 and found.dropped == {}


@pytest.mark.unit
def test_bad_prices_on_rows_out_of_scope_do_not_stop_the_scan() -> None:
    good = row({"Bet365": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1})
    under = {**row({}, side="Under"), "bookmakers": [{"bookmaker": "Bet365", "odd": None}]}
    assists = {**row({}, key="assists"), "line": "x"}

    found = candidates.screen([good, under, assists], GATE)

    assert len(found.candidates) == 1
    assert found.dropped == {"not an over": 1, "stat not in scope": 1}


@pytest.mark.unit
def test_side_and_book_names_are_read_whatever_their_case() -> None:
    rows = [row({"bet365": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1}, side="over")]

    [top] = candidates.screen(rows, GATE).candidates

    assert top["book"] == "Bet365"


@pytest.mark.unit
def test_a_tie_between_owner_books_never_passes() -> None:
    rows = [row({"Bet365": 3.0, "Sky Bet": 3.0, "Betfred": 2.5, "Coral": 2.2})]

    found = candidates.screen(rows, GATE)

    assert found.candidates == () and found.dropped == {"edge under the threshold": 1}


@pytest.mark.unit
def test_the_edge_is_rounded_before_the_threshold_as_the_gate_does() -> None:
    flat = GateConstants(
        market_weight=0.9, threshold=0.03, anchor_power=1.0, min_other_books=3, verify_gap=0.10
    )
    rows = [row({"Bet365": 2.05995, "Betfred": 2.0, "Coral": 1.9, "Ladbrokes": 1.9})]

    [top] = candidates.screen(rows, flat).candidates

    assert top["market_edge"] == 0.03


@pytest.mark.unit
def test_ranked_by_edge_then_price_and_numbered() -> None:
    rows = [
        row({"Bet365": 2.3, "Betfred": 2.1, "Coral": 2.0, "Ladbrokes": 2.0}, player="A"),
        row({"Bet365": 4.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1}, player="B"),
        row({"Bet365": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1}, player="C"),
    ]

    found = candidates.screen(rows, GATE)

    assert [c["player"] for c in found.candidates] == ["B", "C", "A"]
    assert [c["rank"] for c in found.candidates] == [1, 2, 3]
    assert found.candidates[0]["match"] == "Crystal Palace v Manchester United"


@pytest.mark.unit
@pytest.mark.parametrize(
    ("payload", "count"),
    [
        ([], 0),
        ({"data": []}, 0),
        ([{"data": [{"x": 1}]}, {"data": [{"x": 2}, {"x": 3}]}], 3),
        ({"data": [{"x": 1}]}, 1),
        ([{"x": 1}, {"x": 2}], 2),
    ],
)
def test_rows_come_from_a_list_a_page_or_several_pages(payload: Any, count: int) -> None:
    assert len(candidates.rows_of(payload)) == count


@pytest.mark.unit
@pytest.mark.parametrize(
    ("payload", "message"),
    [
        ("text", "a list of rows"),
        ({"rows": []}, "a list of rows"),
        ([1, 2], "row 1 is not an object"),
        ([{"data": "x"}], "page 1"),
    ],
)
def test_unusable_shapes_are_refused(payload: Any, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        candidates.rows_of(payload)


@pytest.mark.unit
@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"bookmakers": [{"bookmaker": "Bet365", "odd": "x"}]}, "odd"),
        ({"bookmakers": [{"bookmaker": "Bet365", "odd": 0.9}]}, "odd"),
        ({"bookmakers": [{"bookmaker": "Bet365", "odd": float("nan")}]}, "odd"),
        ({"bookmakers": "Bet365"}, "bookmakers"),
        (
            {"bookmakers": [{"bookmaker": "Bet365", "odd": 2}, {"bookmaker": "Bet365", "odd": 3}]},
            "twice",
        ),
        ({"line": "1.5"}, "line"),
        ({"line": 2.0}, "line"),
        ({"playerName": None}, "playerName"),
    ],
)
def test_malformed_rows_are_refused_with_the_row_number(
    change: dict[str, Any], message: str
) -> None:
    bad = {**row({"Bet365": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1}), **change}

    with pytest.raises(ValueError, match=rf"row 1\b.*{message}"):
        candidates.screen([bad], GATE)


@pytest.mark.unit
def test_run_returns_the_envelope_with_the_top_and_the_counts() -> None:
    rows = [
        row({"Bet365": p, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1}, player=f"P{p}")
        for p in (2.9, 3.0, 4.0)
    ]

    reply, status = candidates.run(json.dumps({"data": rows}), top=2)

    assert status == 0 and reply["ok"] is True and reply["error"] is None
    data = reply["data"]
    assert data["rows_read"] == 3 and data["passing"] == 3
    assert data["marked_check"] == 3
    assert [c["player"] for c in data["candidates"]] == ["P4.0", "P3.0"]
    assert data["gate"]["threshold"] == load().gate.threshold  # type: ignore[union-attr]
    assert "market alone" in data["note"]


@pytest.mark.unit
@pytest.mark.parametrize(
    ("text", "message"), [("not json", "not valid JSON"), ('"x"', "a list of rows")]
)
def test_run_reports_bad_input_in_the_envelope(text: str, message: str) -> None:
    reply, status = candidates.run(text, top=15)

    assert status == 1 and reply["ok"] is False and reply["data"] is None
    assert message in reply["error"]


@pytest.mark.unit
def test_run_refuses_a_constants_file_without_a_gate(monkeypatch: pytest.MonkeyPatch) -> None:
    real = load()
    monkeypatch.setattr(candidates, "load", lambda: replace(real, gate=None))

    reply, status = candidates.run("[]", top=15)

    assert status == 1 and "gate" in reply["error"]


@pytest.mark.unit
def test_main_reads_stdin_and_rejects_a_top_below_one() -> None:
    out = io.StringIO()

    status = candidates.main(["--top", "5"], io.StringIO("[]"), out)

    assert status == 0 and json.loads(out.getvalue())["data"]["candidates"] == []
    with pytest.raises(SystemExit):
        candidates.main(["--top", "0"], io.StringIO("[]"), io.StringIO())


@pytest.mark.integration
def test_runs_as_a_module_from_the_scripts_folder() -> None:
    rows = [row({"Bet365": 3.0, "Betfred": 2.5, "Coral": 2.2, "Ladbrokes": 2.1})]

    done = subprocess.run(
        [sys.executable, "-m", "fairprice.candidates"],
        input=json.dumps(rows),
        capture_output=True,
        text=True,
        cwd=SCRIPTS,
        check=False,
    )

    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout)["data"]["candidates"][0]["player"] == "Joshua Zirkzee"
