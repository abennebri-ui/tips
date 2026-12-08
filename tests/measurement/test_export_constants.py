"""The backtest verdicts travel with the constants file."""

from __future__ import annotations

import json

import pytest

from measurement import export_constants

pytestmark = pytest.mark.unit


def test_trust_marks_are_read_when_the_backtest_has_written_them(tmp_path) -> None:
    marks = {"pass_mark": "x", "player": {"premier_league": {}}, "team": {}}
    path = tmp_path / "trust.json"
    path.write_text(json.dumps(marks), encoding="utf-8")

    assert export_constants.read_trust(path) == marks


def test_no_trust_file_means_no_marks(tmp_path) -> None:
    assert export_constants.read_trust(tmp_path / "absent.json") is None


def test_a_trust_file_without_its_blocks_is_refused(tmp_path) -> None:
    path = tmp_path / "trust.json"
    path.write_text(json.dumps({"player": {}}), encoding="utf-8")

    with pytest.raises(ValueError, match="missing"):
        export_constants.read_trust(path)


MEASURED = {
    "anchor_power": 1.07,
    "anchor_power_interval": [1.01, 1.125],
    "market_weight": 0.93,
    "market_weight_interval": [0.67, 1.0],
    "lines": 2387,
    "matches": 40,
    "sample": "premier_league, 2026-11-21 to 2026-12-06",
}


def test_gate_settings_join_the_decisions_to_the_measured_margin(tmp_path) -> None:
    path = tmp_path / "gate.json"
    path.write_text(json.dumps(MEASURED), encoding="utf-8")

    gate = export_constants.read_gate(path)

    assert gate["market_weight"]["value"] == 0.9
    assert gate["threshold"]["value"] == 0.03
    assert gate["anchor_power"]["value"] == 1.07
    assert "2387 lines in 40 matches" in gate["anchor_power"]["sample"]
    assert gate["measured_market_weight"]["value"] == 0.93


def test_no_price_backtest_means_no_gate_settings(tmp_path) -> None:
    assert export_constants.read_gate(tmp_path / "absent.json") is None


def test_a_gate_file_without_the_measured_margin_is_refused(tmp_path) -> None:
    path = tmp_path / "gate.json"
    path.write_text(json.dumps({"market_weight": 0.9}), encoding="utf-8")

    with pytest.raises(ValueError, match="anchor_power"):
        export_constants.read_gate(path)
