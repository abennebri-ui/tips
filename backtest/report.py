"""Tables for the backtest report, built from the saved walk-forward rows.

Every number in "reports/Fair price backtest.md" comes from the file this
writes, so the report can be checked or rebuilt after a new run.

Run:  python -m backtest.report [--players FILE] [--teams FILE] [--out FILE]
          [--prices FOLDER --priced-with FILE]   (adds the bookmaker price tables)
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from backtest import score
from backtest.data import fpl
from backtest.prices import anchor, gate, join, margin, schema
from fairprice import constants as shipped

LOG = logging.getLogger("backtest.report")

RESULTS = Path("backtest/results")
DEFAULT_OUT = Path("reports/backtest/tables.md")
DEFAULT_GATE = Path("reports/backtest/gate.json")
DEFAULT_TRUST = Path("reports/backtest/trust.json")
NEW = "new"
LINE_KEY = ["match_id", "player", "stat", "kind", "line"]
SUMMARY_COLUMNS = ["n", "matches", "predicted", "observed", "gap", "se", "log_loss"]
BIN_COLUMNS = ["bin", "n", "predicted", "observed", "gap", "se"]
NOISE_NOTE = "inside two standard errors: could be noise, sample too small to tell"
THREE_DECIMALS = ("log_loss", "brier")
YEARS = ("season",)
WORST_BIN = "largest miss in a bin holding a tenth of the lines"

PRICE_SEASON = 2027
COMPETITION = join.COMPETITION
PASS_MARK = (
    "ten bins by fair chance; a bin passes within two points (2,100 lines or more) or two "
    "standard errors; do not trust if a bin with a tenth of the lines misses by over three points"
)
POINTS = score.POINTS
EDGE_EDGES = (-1.0, -0.2, -0.1, 0.0, 0.1, float("inf"))
EDGE_LABELS = ("below -20%", "-20% to -10%", "-10% to 0%", "0% to 10%", "10% and over")
MATCHES_A_WEEK = 10
MARGIN_COLUMNS = ["n", "matches", "implied", "observed", "margin", "se"]

Section = tuple[str, pd.DataFrame]


def markdown(frame: pd.DataFrame) -> str:
    """A plain markdown table; numbers right-aligned, counts without decimals."""
    numeric = [pd.api.types.is_numeric_dtype(frame[column]) for column in frame.columns]
    header = "| " + " | ".join(str(column) for column in frame.columns) + " |"
    rule = "| " + " | ".join("---:" if is_number else "---" for is_number in numeric) + " |"
    body = [
        "| " + " | ".join(_cell(column, value) for column, value in row.items()) + " |"
        for _, row in frame.iterrows()
    ]
    return "\n".join([header, rule, *body])


def _cell(column: object, value: object) -> str:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.number)):
        return str(value)
    if pd.isna(value):
        return ""
    if column in YEARS:
        return str(int(value))
    if float(value).is_integer() and column not in THREE_DECIMALS:
        return f"{int(value):,}"
    return f"{value:.3f}" if column in THREE_DECIMALS else f"{value:.2f}"


def same_lines(table: pd.DataFrame, key: list[str]) -> pd.DataFrame:
    """Only the lines that every model in the table priced, so scores compare like for like."""
    models = table["model"].nunique()
    priced = table.groupby(key)["model"].transform("nunique")
    return table[priced == models]


def verdict_row(table: pd.DataFrame) -> dict[str, object]:
    """Overall gap, the pass-mark verdict and whether a failure could be chance."""
    overall = score.summary(table.assign(_all=0), ["_all"]).iloc[0]
    bins = score.reliability(table)
    result = score.verdict(bins)
    big = bins[bins["share"] >= score.FAIL_SHARE]
    failing = big[big["gap"].abs() > score.FAIL_GAP]
    within_noise = len(failing) > 0 and bool((failing["gap"].abs() <= 2.0 * failing["se"]).all())
    worst = big.loc[big["gap"].abs().idxmax()]
    return {
        "n": int(overall["n"]),
        "matches": int(overall["matches"]),
        "gap": float(overall["gap"]),
        "se": float(overall["se"]),
        WORST_BIN: f"{worst['bin']}: {worst['gap']:+.1f} (se {worst['se']:.1f})",
        "verdict": result,
        "note": NOISE_NOTE if result == score.DO_NOT_TRUST and within_noise else "",
    }


def _verdicts(table: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    rows = [
        {**dict(zip(by, key, strict=True)), **verdict_row(group)}
        for key, group in table.groupby(by, sort=True)
    ]
    return pd.DataFrame(rows)


def _bins(table: pd.DataFrame, by: str) -> pd.DataFrame:
    parts = [
        score.reliability(group)[BIN_COLUMNS].assign(**{by: key})
        for key, group in table.groupby(by, sort=True)
    ]
    return pd.concat(parts, ignore_index=True)[[by, *BIN_COLUMNS]]


def _kind_of_bet(table: pd.DataFrame) -> pd.Series:
    """Starter own count, starter with his replacement's count, or substitute."""
    carried = table["kind"] == "carry"
    label = table["started"].map({True: "starter", False: "substitute"})
    return label.where(~carried, "starter, replacement counts")


def player_sections(table: pd.DataFrame) -> list[Section]:
    """Tables for the Premier League player props."""
    own = table[table["started"] & (table["kind"] == "own")]
    new = table[table["model"] == NEW]
    new_own = own[own["model"] == NEW]
    by_kind = new.assign(bet=_kind_of_bet(new))
    return [
        (
            "Starters, own count: every model on the same lines",
            score.summary(same_lines(own, LINE_KEY), ["stat", "model"])[
                ["stat", "model", *SUMMARY_COLUMNS]
            ],
        ),
        (
            "New prices by line (starters, own count)",
            score.summary(new_own, ["stat", "line"])[["stat", "line", *SUMMARY_COLUMNS]],
        ),
        ("Verdict by stat and kind of bet (new prices)", _verdicts(by_kind, ["stat", "bet"])),
        (
            "New prices by season (starters, own count)",
            score.summary(new_own, ["stat", "season"])[["stat", "season", *SUMMARY_COLUMNS]],
        ),
        ("Predicted against observed in ten bins (starters, own count)", _bins(new_own, "stat")),
    ]


def team_sections(table: pd.DataFrame) -> list[Section]:
    """Tables for team props in every league tier with match statistics."""
    new = table[table["model"] == NEW]
    key = ["match_id", "stat", "line"]
    return [
        (
            "Every model on the same lines, all tiers",
            score.summary(same_lines(table, key), ["stat", "model"])[
                ["stat", "model", *SUMMARY_COLUMNS]
            ],
        ),
        ("Verdict by stat and league tier (new prices)", _verdicts(new, ["stat", "tier"])),
    ]


def _nested(verdicts: pd.DataFrame, outer: str, inner: str) -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for row in verdicts.itertuples(index=False):
        out.setdefault(getattr(row, outer), {})[getattr(row, inner)] = row.verdict
    return out


def trust_marks(players: pd.DataFrame, teams: pd.DataFrame) -> dict[str, object]:
    """The verdicts alone, in the shape stored beside the constants."""
    new = players[players["model"] == NEW]
    by_kind = _verdicts(new.assign(bet=_kind_of_bet(new)), ["stat", "bet"])
    by_tier = _verdicts(teams[teams["model"] == NEW], ["stat", "tier"])
    return {
        "pass_mark": PASS_MARK,
        "player": {COMPETITION: _nested(by_kind, "stat", "bet")},
        "team": _nested(by_tier, "tier", "stat"),
    }


def _forecasts(lines: pd.DataFrame, assumed_margin: float) -> pd.DataFrame:
    """Each way of putting a chance on the same lines, scored on what happened."""
    market = gate.market_chance(lines["best"], assumed_margin)
    ways = {
        "new fair price": lines["p"],
        "bookmaker's own price, as it stands": 1.0 / lines["price"],
    }
    ways["best price anywhere, less the assumed margin"] = market
    for setting in gate.CANDIDATES:
        weight = setting.market_weight
        ways[f"blend with {weight:.0%} market weight"] = weight * market + (1 - weight) * lines["p"]
    rows = [
        {"chance from": name, **score.summary(lines.assign(p=p, _all=0), ["_all"]).iloc[0]}
        for name, p in ways.items()
    ]
    return pd.DataFrame(rows)[["chance from", *SUMMARY_COLUMNS]]


def _gate_table(decision: dict[str, object], later_matches: int) -> pd.DataFrame:
    rows = []
    record: dict[str, dict[str, float]] = decision["second_half"]  # type: ignore[assignment]
    for label, result in record.items():
        per_week = MATCHES_A_WEEK * result["n"] / later_matches if later_matches else 0.0
        rows.append({"setting": label, "bets a week (10 matches)": per_week, **result})
    return pd.DataFrame(rows)


def gate_note(decision: dict[str, object], weight_on_all: float) -> str:
    """The gate result in words, with the weight every line together would choose."""
    accepted = "accepted" if decision["accepted"] else "not accepted"
    return (
        f"Market weight fitted on the earlier half ({decision['first_half_lines']:,} lines): "
        f"{decision['fitted_weight']:.2f}. Setting nearer to it: {decision['chosen']}. "
        f"On the later half ({decision['second_half_lines']:,} lines) it is {accepted} "
        "by the rule. "
        f"On every line together the fitted weight is {weight_on_all:.2f} "
        "(not part of the rule: it has seen the lines it is scored on)."
    )


def _by_line(lines: pd.DataFrame) -> pd.DataFrame:
    """What the price implied, what the fair price said and what happened, per line."""
    table = lines.assign(implied=POINTS / lines["price"], fair=POINTS * lines["p"])
    grouped = table.groupby(["stat", "line"])
    out = grouped.agg(
        n=("hit", "size"),
        matches=("match_id", "nunique"),
        implied=("implied", "mean"),
        fair=("fair", "mean"),
        observed=("hit", "mean"),
    ).reset_index()
    out = out.assign(observed=POINTS * out["observed"])
    return out.rename(columns={"implied": "price implies", "fair": "fair chance"})


def by_edge(lines: pd.DataFrame) -> pd.DataFrame:
    """How bets fared, grouped by the edge the fair price alone claimed at the price taken."""
    edge = lines["price"] * lines["p"] - 1.0
    band = pd.cut(edge, EDGE_EDGES, labels=EDGE_LABELS, right=False)
    table = lines.assign(band=band, returned=lines["hit"] * lines["price"] - 1.0)
    rows = []
    for label, group in table.groupby("band", observed=True):
        match, miss = group["match_id"].to_numpy(), (group["hit"] - group["p"]).to_numpy(float)
        rows.append(
            {
                "edge claimed": str(label),
                "n": len(group),
                "matches": group["match_id"].nunique(),
                "price implies": POINTS * float((1.0 / group["price"]).mean()),
                "fair chance": POINTS * float(group["p"].mean()),
                "observed": POINTS * float(group["hit"].mean()),
                "observed less fair": POINTS * float(miss.mean()),
                "se": POINTS * score.clustered_se(miss, match),
                "return per pound": float(group["returned"].mean()),
                "return se": score.clustered_se(group["returned"].to_numpy(), match),
            }
        )
    return pd.DataFrame(rows)


def _gate_on_all(lines: pd.DataFrame, assumed_margin: float) -> pd.DataFrame:
    record = {
        setting.label: gate.check(gate.passed(lines, setting, assumed_margin))
        for setting in gate.CANDIDATES
    }
    return _gate_table({"second_half": record}, lines["match_id"].nunique())


def _role(bets: pd.DataFrame) -> pd.Series:
    return bets["started"].astype(bool).map({True: "starter", False: "substitute"})


def _margin_sections(standing: pd.DataFrame, starters: pd.DataFrame) -> list[Section]:
    by_role = margin.margin_table(standing.assign(role=_role(standing)), ["book", "role"])
    by_band = margin.margin_table(margin.with_band(starters), ["book", "band"])
    return [
        ("Margin by bookmaker and whether he started", by_role[["book", "role", *MARGIN_COLUMNS]]),
        (
            "Margin by bookmaker (starters)",
            margin.margin_table(starters, ["book"])[["book", *MARGIN_COLUMNS]],
        ),
        (
            "Margin by bookmaker and stat (starters)",
            margin.margin_table(starters, ["book", "stat"])[["book", "stat", *MARGIN_COLUMNS]],
        ),
        (
            "Margin by bookmaker and price band (starters)",
            by_band[["book", "band", *MARGIN_COLUMNS]],
        ),
    ]


def price_sections(bets: pd.DataFrame, assumed_margin: float) -> tuple[list[Section], str]:
    """Tables for the bookmaker price half, and the one-line gate result.

    Everything after the first margin table is on starters only: the skill bets
    once the line-ups are known, and a bet on a man who began on the bench is a
    different bet (it stands at some bookmakers and mostly loses).
    """
    standing = bets[bets["status"] == join.BET]
    starters = standing[standing["started"].astype(bool)]
    lines = gate.one_per_line(starters)
    decision = gate.decide(starters, assumed_margin)
    later = gate.halves(lines)[1]["match_id"].nunique()
    fate = bets.groupby(["book", "status"]).size().unstack(fill_value=0).reset_index()
    sections = [
        ("What became of each pulled price", fate),
        *_margin_sections(standing, starters),
        (
            "Margin of the best price anywhere (starters)",
            margin.margin_table(lines, ["stat"], price="best")[["stat", *MARGIN_COLUMNS]],
        ),
        ("Price, fair chance and result by stat and line (starters)", _by_line(lines)),
        ("Each chance scored on the same lines (starters)", _forecasts(lines, assumed_margin)),
        ("Results by the edge the fair price claimed (starters)", by_edge(lines)),
        (
            "Gate settings on the later half of the matches (starters)",
            _gate_table(decision, later),
        ),
        (
            "Gate settings on every match (starters; includes the fitting half)",
            _gate_on_all(lines, assumed_margin),
        ),
    ]
    return sections, gate_note(decision, gate.fit_weight(lines, assumed_margin))


def load_bets(folder: Path, priced_with: Path, fpl_root: Path) -> pd.DataFrame:
    """Read every pulled file in the folder and tie it to predictions and outcomes."""
    files = sorted(folder.glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"no pulled price files in {folder}")
    prices = schema.validate(pd.concat([schema.read(path) for path in files], ignore_index=True))
    table = pd.read_pickle(priced_with)
    lines = table[table["model"] == NEW]
    appeared = fpl.load_player_matches(fpl_root, PRICE_SEASON)
    return join.to_bets(
        prices,
        lines,
        fpl.load_names(fpl_root, PRICE_SEASON),
        fpl.load_matches(fpl_root, PRICE_SEASON).assign(season=PRICE_SEASON),
        shipped.load().rules,
        PRICE_SEASON,
        appeared[appeared["minutes"] > 0],
    )


def anchor_measure(bets: pd.DataFrame) -> dict[str, object]:
    """The margin on the best price and the market weight, on starters' bets that stood."""
    standing = bets[(bets["status"] == join.BET) & bets["started"].fillna(False).astype(bool)]
    if standing.empty:
        raise ValueError("no bet stood on a starter, so the anchor cannot be measured")
    dates = pd.to_datetime(standing["date"])
    sample = f"{COMPETITION}, {dates.min():%Y-%m-%d} to {dates.max():%Y-%m-%d}"
    return {**anchor.measure(gate.one_per_line(standing)), "sample": sample}


def _write(title: str, sections: list[Section]) -> list[str]:
    lines = [f"## {title}", ""]
    for heading, frame in sections:
        lines += [f"### {heading}", "", markdown(frame), ""]
    return lines


def build(
    players: pd.DataFrame,
    teams: pd.DataFrame,
    bets: pd.DataFrame | None = None,
    assumed_margin: float = 0.0,
) -> str:
    """The whole tables file as markdown; the price half only when bets are given."""
    lines = [
        "# Fair price backtest: tables",
        "",
        "Gaps are observed minus predicted, in percentage points; a positive gap means the "
        "bet landed more often than the fair price said. Standard errors treat a match as "
        "one unit. Written by `python -m backtest.report`.",
        "",
        *_write("Premier League player props", player_sections(players)),
        *_write("Team props by league tier", team_sections(teams)),
    ]
    if bets is not None:
        sections, note = price_sections(bets, assumed_margin)
        lines += [*_write("Bookmaker prices against results", sections), note, ""]
    return "\n".join(lines)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--players", type=Path, default=RESULTS / "players_heldout.pkl")
    parser.add_argument("--teams", type=Path, default=RESULTS / "teams_heldout.pkl")
    parser.add_argument("--prices", type=Path, help="folder of pulled price files")
    parser.add_argument("--priced-with", type=Path, default=RESULTS / "players_shipped.pkl")
    parser.add_argument("--fpl", type=Path, default=Path("data/fplci"))
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--trust", type=Path, default=DEFAULT_TRUST)
    parser.add_argument("--gate", type=Path, default=DEFAULT_GATE)
    args = parser.parse_args()
    bets, assumed = None, 0.0
    if args.prices is not None:
        bets = load_bets(args.prices, args.priced_with, args.fpl)
        assumed = shipped.load().assumptions.one_sided_margin
    players, teams = pd.read_pickle(args.players), pd.read_pickle(args.teams)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(build(players, teams, bets, assumed) + "\n", encoding="utf-8")
    marks = json.dumps(trust_marks(players, teams), indent=1)
    args.trust.write_text(marks + "\n", encoding="utf-8")
    LOG.info("wrote %s and %s", args.out, args.trust)
    if bets is not None:
        measured = json.dumps(anchor_measure(bets), indent=1)
        args.gate.write_text(measured + "\n", encoding="utf-8")
        LOG.info("wrote %s", args.gate)


if __name__ == "__main__":
    main()
