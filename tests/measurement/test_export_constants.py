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
