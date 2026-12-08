"""The report tables are built from saved walk-forward rows."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from backtest import report, score


def _rows(
    model: str, p: float, hit_rate: float, matches: int = 40, stat: str = "shots"
) -> pd.DataFrame:
    """One line per match with a fixed fair chance and an exact hit rate."""
    hits = np.zeros(matches, dtype=int)
    hits[: round(hit_rate * matches)] = 1
    return pd.DataFrame(
        {
            "match_id": np.arange(matches),
            "player": 7,
            "stat": stat,
            "kind": "own",
            "line": 0.5,
            "model": model,
            "p": p,
            "hit": hits,
            "started": True,
            "season": 2026,
        }
    )


def test_markdown_table_has_a_header_rule_and_one_line_per_row() -> None:
    frame = pd.DataFrame({"stat": ["shots", "fouls"], "gap": [1.234, -0.5]})

    text = report.markdown(frame)

    lines = text.splitlines()
    assert lines[0] == "| stat | gap |"
    assert lines[1] == "| --- | ---: |"
    assert lines[2] == "| shots | 1.23 |"
    assert len(lines) == 4


def test_markdown_writes_whole_numbers_without_decimals() -> None:
    frame = pd.DataFrame({"n": [1200], "matches": [40.0]})

    assert report.markdown(frame).splitlines()[2] == "| 1,200 | 40 |"


def test_markdown_writes_a_season_as_a_year_not_a_quantity() -> None:
    frame = pd.DataFrame({"season": np.array([2027]), "n": np.array([11168])})

    assert report.markdown(frame).splitlines()[2] == "| 2027 | 11,168 |"


def test_verdict_row_reports_the_gap_and_the_rule_verdict() -> None:
    table = _rows("new", p=0.50, hit_rate=0.50)

    row = report.verdict_row(table)

    assert row["verdict"] == score.TRUST
    assert row["gap"] == pytest.approx(0.0)
    assert row["note"] == ""


def test_verdict_row_says_when_a_failure_is_within_noise() -> None:
    # 40 matches at 50%: one standard error is about 8 points, so a 5 point miss fails
    # the 3 point rule and is still well inside two standard errors.
    table = _rows("new", p=0.50, hit_rate=0.55)

    row = report.verdict_row(table)

    assert row["verdict"] == score.DO_NOT_TRUST
    assert "noise" in row["note"]


def test_verdict_row_has_no_noise_note_for_a_clear_failure() -> None:
    table = _rows("new", p=0.50, hit_rate=0.75, matches=400)

    row = report.verdict_row(table)

    assert row["verdict"] == score.DO_NOT_TRUST
    assert row["note"] == ""


def test_same_lines_keeps_only_lines_every_model_priced() -> None:
    new = _rows("new", 0.5, 0.5, matches=40)
    old = _rows("v4", 0.4, 0.5, matches=30)

    kept = report.same_lines(pd.concat([new, old]), ["match_id", "player", "stat", "line"])

    assert kept.groupby("model").size().to_dict() == {"new": 30, "v4": 30}


def test_player_sections_cover_models_lines_verdicts_and_seasons() -> None:
    table = pd.concat([_rows("new", 0.5, 0.5), _rows("v4", 0.4, 0.5), _rows("position", 0.3, 0.5)])

    sections = dict(report.player_sections(table))

    assert set(sections) >= {
        "Starters, own count: every model on the same lines",
        "New prices by line (starters, own count)",
        "Verdict by stat and kind of bet (new prices)",
        "New prices by season (starters, own count)",
    }
    models = sections["Starters, own count: every model on the same lines"]
    assert models["model"].tolist() == ["new", "position", "v4"]


def test_team_sections_give_a_verdict_per_stat_and_tier() -> None:
    table = _rows("new", 0.5, 0.5).assign(tier="Top five leagues")

    sections = dict(report.team_sections(table))

    verdicts = sections["Verdict by stat and league tier (new prices)"]
    assert verdicts[["stat", "tier", "verdict"]].values.tolist() == [
        ["shots", "Top five leagues", score.TRUST]
    ]


def test_build_writes_a_heading_for_every_section() -> None:
    players = pd.concat([_rows("new", 0.5, 0.5), _rows("v4", 0.4, 0.5)])
    teams = _rows("new", 0.5, 0.5).assign(tier="Championship")

    text = report.build(players, teams)

    assert text.startswith("# Fair price backtest: tables")
    assert "## Premier League player props" in text
    assert "## Team props by league tier" in text
    assert "### Verdict by stat and league tier (new prices)" in text


def test_trust_marks_give_one_verdict_per_stat_and_kind_or_tier() -> None:
    players = pd.concat([_rows("new", 0.5, 0.5), _rows("v4", 0.4, 0.5)])
    teams = _rows("new", 0.5, 0.75, matches=400).assign(tier="Championship")

    marks = report.trust_marks(players, teams)

    assert marks["player"]["premier_league"] == {"shots": {"starter": score.TRUST}}
    assert marks["team"] == {"Championship": {"shots": score.DO_NOT_TRUST}}
    assert "two points" in marks["pass_mark"]


def _bets(matches: int = 40, per_match: int = 12) -> pd.DataFrame:
    rng = np.random.default_rng(11)
    size = matches * per_match
    real = rng.uniform(0.3, 0.7, size)
    return pd.DataFrame(
        {
            "match_id": np.repeat(np.arange(matches), per_match),
            "date": np.repeat(pd.date_range("2026-11-01", periods=matches, freq="D"), per_match),
            "player": np.tile(np.arange(per_match), matches),
            "stat": "shots",
            "line": 0.5,
            "book": np.where(np.arange(size) % 2 == 0, "Bet365", "Sky Bet"),
            "price": 0.95 / real,
            "best": 1.0 / real,
            "status": np.where(np.arange(size) % 10 == 9, "void: did not start", "bet"),
            "started": np.arange(size) % 7 != 0,
            "p": np.clip(real + rng.normal(0, 0.05, size), 0.05, 0.95),
            "hit": (rng.uniform(size=size) < real).astype(int),
        }
    )


def test_price_sections_count_fates_and_measure_margin_only_on_bets_that_stood() -> None:
    bets = _bets()

    sections, note = report.price_sections(bets, assumed_margin=0.0)

    tables = dict(sections)
    fate = tables["What became of each pulled price"].set_index("book")
    assert fate.loc["Bet365", "bet"] + fate.loc["Bet365", "void: did not start"] == 240
    by_role = tables["Margin by bookmaker and whether he started"]
    assert by_role["n"].sum() == int((bets["status"] == "bet").sum())
    starters = int(((bets["status"] == "bet") & bets["started"]).sum())
    assert tables["Margin by bookmaker (starters)"]["n"].sum() == starters
    assert "Market weight fitted on the earlier half" in note


def test_price_sections_score_every_way_of_setting_a_chance() -> None:
    sections, _ = report.price_sections(_bets(), assumed_margin=0.0)

    scored = dict(sections)["Each chance scored on the same lines (starters)"]

    assert scored["chance from"].tolist()[:2] == [
        "new fair price",
        "bookmaker's own price, as it stands",
    ]
    assert len(scored) == 3 + len(report.gate.CANDIDATES)


def test_gate_table_has_a_line_per_setting_with_bets_a_week() -> None:
    sections, _ = report.price_sections(_bets(), assumed_margin=0.0)

    table = dict(sections)["Gate settings on the later half of the matches (starters)"]

    assert table["setting"].tolist() == [setting.label for setting in report.gate.CANDIDATES]
    assert (table["bets a week (10 matches)"] >= 0).all()


def test_price_sections_set_price_fair_chance_and_result_side_by_side() -> None:
    sections, _ = report.price_sections(_bets(), assumed_margin=0.0)

    table = dict(sections)["Price, fair chance and result by stat and line (starters)"]

    assert table[["stat", "line"]].values.tolist() == [["shots", 0.5]]
    row = table.iloc[0]
    bets = _bets()
    assert row["n"] == int(((bets["status"] == "bet") & bets["started"]).sum())
    assert 0 < row["fair chance"] < 100 and 0 < row["price implies"] < 100


def test_gate_note_also_gives_the_weight_fitted_on_every_line() -> None:
    _, note = report.price_sections(_bets(), assumed_margin=0.0)

    assert "On every line together" in note


def test_price_sections_show_how_bets_fared_by_the_edge_the_fair_price_claimed() -> None:
    sections, _ = report.price_sections(_bets(), assumed_margin=0.0)

    table = dict(sections)["Results by the edge the fair price claimed (starters)"]

    bets = _bets()
    assert table["n"].sum() == int(((bets["status"] == "bet") & bets["started"]).sum())
    assert list(table.columns) == [
        "edge claimed",
        "n",
        "matches",
        "price implies",
        "fair chance",
        "observed",
        "observed less fair",
        "se",
        "return per pound",
        "return se",
    ]


def test_edge_bands_put_a_bet_in_the_band_its_edge_falls_in() -> None:
    lines = pd.DataFrame(
        {
            "match_id": [1, 2, 3],
            "price": [2.0, 2.0, 2.0],
            "p": [0.30, 0.52, 0.60],
            "hit": [0, 1, 1],
        }
    )

    table = report.by_edge(lines)

    assert table["edge claimed"].tolist() == ["below -20%", "0% to 10%", "10% and over"]
    assert table["return per pound"].tolist() == [-1.0, 1.0, 1.0]


def test_gate_settings_are_also_shown_on_every_match() -> None:
    sections, _ = report.price_sections(_bets(), assumed_margin=0.0)

    table = dict(sections)["Gate settings on every match (starters; includes the fitting half)"]

    assert table["setting"].tolist() == [setting.label for setting in report.gate.CANDIDATES]


def test_build_adds_the_price_half_only_when_bets_are_given() -> None:
    players = pd.concat([_rows("new", 0.5, 0.5), _rows("v4", 0.4, 0.5)])
    teams = _rows("new", 0.5, 0.5).assign(tier="Championship")

    without = report.build(players, teams)
    with_prices = report.build(players, teams, _bets(), 0.0)

    assert "Bookmaker prices against results" not in without
    assert "## Bookmaker prices against results" in with_prices


def test_anchor_is_measured_on_starters_bets_that_stood() -> None:
    bets = _bets()

    measured = report.anchor_measure(bets)

    stood = bets[(bets["status"] == "bet") & bets["started"]]
    assert measured["lines"] == len(stood.drop_duplicates(["match_id", "player"]))
    assert measured["matches"] == 40
    assert measured["sample"] == "premier_league, 2026-11-01 to 2026-12-10"
    assert 0.9 <= measured["anchor_power"] <= 1.3


def test_anchor_cannot_be_measured_when_no_bet_stood_on_a_starter() -> None:
    bets = _bets().assign(status="void: did not start")

    with pytest.raises(ValueError, match="no bet stood on a starter"):
        report.anchor_measure(bets)


def test_load_bets_needs_pulled_files(tmp_path) -> None:
    with pytest.raises(FileNotFoundError, match="no pulled price files"):
        report.load_bets(tmp_path, tmp_path / "x.pkl", tmp_path)
