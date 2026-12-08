"""Load and check the measured constants that sit beside this file.

Every number the pricing uses comes from constants.json, written by the
measurement scripts with its source, sample and a security mark. Nothing is
hard-coded in the pricing modules.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fairprice.gate import GateConstants
from fairprice.minutes import BenchMinutes, MinutesConstants, PositionMinutes
from fairprice.player_mean import PlayerStatConstants
from fairprice.settlement import Rule, RuleEntry
from fairprice.team_mean import TeamStatConstants

DEFAULT_PATH = Path(__file__).with_name("constants.json")
VENUE_RANGE = (0.5, 1.5)
DISPERSION_RANGE = (0.5, 3.0)
VIEWS = ("own", "opponent")
PROBABILITY_TOLERANCE = 1e-3
MARGIN_RANGE = (0.0, 0.5)
UNIT_RANGE = (0.0, 1.0)
POWER_RANGE = (0.8, 1.5)
MAX_BOOKS = 50


@dataclass(frozen=True)
class Driver:
    """Which team stat moves a player stat in a given match, and from whose side."""

    team_stat: str
    view: str


@dataclass(frozen=True)
class CardConstants:
    given_fouls: Mapping[str, tuple[float, ...]]
    reference_cards_per_game: float
    referee_shrink_k: float
    security: str


@dataclass(frozen=True)
class Assumptions:
    """Values no data in hand could measure; stated so they can be challenged."""

    one_sided_margin: float
    p_appear_if_benched: float


@dataclass(frozen=True)
class Constants:
    version: str
    generated: str
    team: Mapping[str, TeamStatConstants]
    player: Mapping[str, PlayerStatConstants]
    drivers: Mapping[str, Driver | None]
    minutes: MinutesConstants
    cards: CardConstants
    rules: tuple[RuleEntry, ...]
    assumptions: Assumptions
    gate: GateConstants | None = None


def _require(block: Mapping[str, Any], key: str, where: str) -> Any:
    if key not in block:
        raise ValueError(f"constants file is missing '{key}' in {where}")
    return block[key]


def _in_range(value: float, bounds: tuple[float, float], name: str) -> float:
    if not bounds[0] <= value <= bounds[1]:
        raise ValueError(f"{name} = {value} is outside the plausible range {bounds}")
    return float(value)


def _positive(block: Mapping[str, Any], key: str, where: str) -> float:
    value = _require(block, key, where)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{where}.{key} must be a number above zero, got {value!r}")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{where}.{key} must be a number above zero, got {value!r}")
    return float(value)


def _finite(block: Mapping[str, Any], key: str, where: str) -> float:
    value = _require(block, key, where)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{where}.{key} must be a finite number, got {value!r}")
    return float(value)


def _probabilities(values: Sequence[float], where: str) -> tuple[float, ...]:
    """Check a rounded probability list adds up, then remove the rounding error."""
    total = float(sum(values))
    if any(v < 0 for v in values) or abs(total - 1.0) > PROBABILITY_TOLERANCE:
        raise ValueError(f"{where} probabilities do not add up to 1")
    return tuple(float(v) / total for v in values)


def _team(stat: str, block: Mapping[str, Any]) -> TeamStatConstants:
    where = f"team.{stat}"
    return TeamStatConstants(
        venue_home=_in_range(_require(block, "venue_home", where), VENUE_RANGE, f"{where}.venue"),
        venue_away=_in_range(_require(block, "venue_away", where), VENUE_RANGE, f"{where}.venue"),
        shrink_k_for=_positive(block, "shrink_k_for", where),
        shrink_k_against=_positive(block, "shrink_k_against", where),
        half_life=_positive(block, "half_life", where),
        dispersion=_in_range(
            _require(block, "dispersion", where), DISPERSION_RANGE, f"{where}.dispersion"
        ),
        odds_c=_finite(block, "odds_c", where),
        odds_w=_finite(block, "odds_w", where),
        odds_sup=_finite(block, "odds_sup", where),
        odds_total=_finite(block, "odds_total", where),
        security=str(_require(block, "security", where)),
    )


def _player(stat: str, block: Mapping[str, Any]) -> PlayerStatConstants:
    where = f"player.{stat}"
    return PlayerStatConstants(
        shrink_k=_positive(block, "shrink_k", where),
        half_life=_positive(block, "half_life", where),
        dispersion=_in_range(
            _require(block, "dispersion", where), DISPERSION_RANGE, f"{where}.dispersion"
        ),
        position_per90=dict(_require(block, "position_per90", where)),
        replacement_per90=dict(_require(block, "replacement_per90", where)),
        sub_multiplier=dict(_require(block, "sub_multiplier", where)),
        prior_shrink_k=_positive(block, "prior_shrink_k", where),
        penalty_taker_add=float(block.get("penalty_taker_add", 0.0)),
        security=str(_require(block, "security", where)),
    )


def _driver(stat: str, block: Mapping[str, Any], team_stats: Mapping[str, Any]) -> Driver | None:
    raw = block.get("driver")
    if raw is None:
        return None
    where = f"player.{stat}.driver"
    driver = Driver(str(_require(raw, "team_stat", where)), str(_require(raw, "view", where)))
    if driver.view not in VIEWS:
        raise ValueError(f"{where}.view must be one of {VIEWS}")
    if driver.team_stat not in team_stats:
        raise ValueError(f"{where}.team_stat {driver.team_stat!r} is not a measured team stat")
    return driver


def _minutes(block: Mapping[str, Any], p_appear: float) -> MinutesConstants:
    """``p_appear`` is the assumed chance a benched player comes on; a position's
    own measured ``p_appear``, once there is one, takes its place."""
    starter = {
        position: PositionMinutes(
            float(row["p_full"]),
            tuple(row["exit_minutes"]),
            _probabilities(row["exit_probs"], f"minutes.starter.{position}"),
        )
        for position, row in _require(block, "starter", "minutes").items()
    }
    bench = {
        position: BenchMinutes(
            _in_range(row.get("p_appear", p_appear), UNIT_RANGE, f"minutes.bench.{position}"),
            tuple(row["minutes"]),
            _probabilities(row["probs"], f"minutes.bench.{position}"),
        )
        for position, row in _require(block, "bench", "minutes").items()
    }
    for position, row in starter.items():
        if not 0 <= row.p_full <= 1:
            raise ValueError(f"minutes.starter.{position}.p_full must be between 0 and 1")
    return MinutesConstants(starter, bench, float(_require(block, "finish_shrink_k", "minutes")))


def _cards(block: Mapping[str, Any]) -> CardConstants:
    return CardConstants(
        given_fouls={
            position: tuple(float(v) for v in values)
            for position, values in _require(block, "given_fouls", "cards").items()
        },
        reference_cards_per_game=_positive(block, "reference_cards_per_game", "cards"),
        referee_shrink_k=_positive(block, "referee_shrink_k", "cards"),
        security=str(_require(block, "security", "cards")),
    )


def _assumptions(block: Mapping[str, Any]) -> Assumptions:
    def value(key: str, bounds: tuple[float, float]) -> float:
        row = _require(block, key, "assumptions")
        return _in_range(_finite(row, "value", f"assumptions.{key}"), bounds, f"assumptions.{key}")

    return Assumptions(
        one_sided_margin=value("one_sided_margin", MARGIN_RANGE),
        p_appear_if_benched=value("p_appear_if_benched", UNIT_RANGE),
    )


def _gate(block: Mapping[str, Any] | None) -> GateConstants | None:
    """The decision settings; None for a constants file written before there was a gate."""
    if block is None:
        return None

    def value(key: str, bounds: tuple[float, float]) -> float:
        row = _require(block, key, "gate")
        return _in_range(_finite(row, "value", f"gate.{key}"), bounds, f"gate.{key}")

    books = value("min_other_books", (0, MAX_BOOKS))
    if books != int(books):
        raise ValueError(f"gate.min_other_books must be a whole number, got {books!r}")
    return GateConstants(
        market_weight=value("market_weight", UNIT_RANGE),
        threshold=value("threshold", MARGIN_RANGE),
        anchor_power=value("anchor_power", POWER_RANGE),
        min_other_books=int(books),
        verify_gap=value("verify_gap", UNIT_RANGE),
    )


def _rules(table: Sequence[Mapping[str, Any]]) -> tuple[RuleEntry, ...]:
    return tuple(
        RuleEntry(
            str(_require(row, "bookmaker", "settlement")),
            str(_require(row, "competition", "settlement")),
            str(_require(row, "market", "settlement")),
            Rule(_require(row, "rule", "settlement")),
            str(row.get("source", "owner-reported")),
        )
        for row in table
    )


def parse(raw: Mapping[str, Any]) -> Constants:
    """Turn the decoded JSON into checked, immutable constants."""
    meta = _require(raw, "meta", "the file")
    players = _require(raw, "player", "the file")
    assumptions = _assumptions(_require(raw, "assumptions", "the file"))
    team = {stat: _team(stat, block) for stat, block in _require(raw, "team", "the file").items()}
    return Constants(
        version=str(_require(meta, "version", "meta")),
        generated=str(_require(meta, "generated", "meta")),
        team=team,
        player={stat: _player(stat, block) for stat, block in players.items()},
        drivers={stat: _driver(stat, block, team) for stat, block in players.items()},
        minutes=_minutes(_require(raw, "minutes", "the file"), assumptions.p_appear_if_benched),
        cards=_cards(_require(raw, "cards", "the file")),
        rules=_rules(_require(raw, "settlement", "the file")),
        assumptions=assumptions,
        gate=_gate(raw.get("gate")),
    )


def load(path: Path | None = None) -> Constants:
    """Read constants.json (the copy beside this file unless a path is given)."""
    source = DEFAULT_PATH if path is None else path
    if not source.exists():
        raise FileNotFoundError(f"constants file not found at {source}")
    try:
        with source.open(encoding="utf-8") as handle:
            raw = json.load(handle)
    except json.JSONDecodeError as error:
        raise ValueError(f"constants file {source.name} is not valid JSON: {error}") from error
    return parse(raw)
