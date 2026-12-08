"""Old against new on one saved match request."""

import json
from pathlib import Path

import pytest

from backtest.compare_v4 import HEADER, compare

REQUEST = (
    Path(__file__).parents[2] / "reports" / "dry-run" / "2026-12-12_man-city_v_chelsea.request.json"
)


@pytest.mark.integration
def test_table_has_a_row_per_team_and_player_line() -> None:
    request = json.loads(REQUEST.read_text(encoding="utf-8"))

    table = compare(request)

    lines = table.splitlines()
    assert "\n".join(lines[:2]) == HEADER
    team_lines = sum(len(v) for side in request["teams"].values() for v in side["lines"].values())
    player_lines = sum(
        len(block["lines"])
        for player in request["players"]
        for stat, block in player["stats"].items()
        if stat != "card"
    )
    assert len(lines) - 2 == team_lines + player_lines


@pytest.mark.integration
def test_compare_does_not_change_the_request_it_is_given() -> None:
    request = json.loads(REQUEST.read_text(encoding="utf-8"))
    before = json.dumps(request, sort_keys=True)

    compare(request)

    assert json.dumps(request, sort_keys=True) == before
