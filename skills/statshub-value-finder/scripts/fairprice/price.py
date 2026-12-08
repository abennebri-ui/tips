"""Price one match: team means first, then each player under each settlement rule.

Input and output are plain dictionaries so the same code serves the command
line, the skill and the backtest. The input layout is described in SKILL.md
and shown in tests/fairprice/fixtures/example_batch.json.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

from fairprice.cards import card_chance, either_carded, referee_factor
from fairprice.constants import Constants
from fairprice.counts import Pmf, fair_odds, p_over, pmf
from fairprice.devig import MatchOdds, match_odds
from fairprice.minutes import FULL_MATCH, MinutesDist, bench_minutes, starter_minutes
from fairprice.player_mean import PlayerMatch, PlayerRate, match_factor, player_rate
from fairprice.positions import position_group
from fairprice.rates import shrink_ratio
from fairprice.settlement import Rule, any_part, carry_over, lookup_rule, must_start
from fairprice.team_mean import History, TeamMatch, TeamMean, TeamSummary, team_mean

SIDES = ("home", "away")
STATUSES = ("starter", "bench", "unconfirmed")
CARD = "card"
CARD_RATE_STAT = "fouls"
CARD_LINES = (0.5,)
DEFAULT_LINES = (0.5, 1.5, 2.5)
SEASON_RATIO_SHRINK_K = 10.0
DEFAULT_BOOKMAKERS = ("Bet365", "Sky Bet", "Paddy Power")
VOID_IF_BENCHED = "void: he does not start"

LinePrices = dict[str, dict[str, float | None]]
TeamMeans = Mapping[str, Mapping[str, TeamMean]]


def _need(block: Mapping[str, Any], key: str, where: str) -> Any:
    if key not in block or block[key] is None:
        raise ValueError(f"missing '{key}' in {where}")
    return block[key]


def _other(side: str) -> str:
    return "away" if side == "home" else "home"


def _round(value: float) -> float:
    return round(float(value), 4)


def _odds(request: Mapping[str, Any]) -> dict[str, MatchOdds] | None:
    raw = request.get("odds")
    if not raw:
        return None
    home, draw, away, over, under = (
        float(_need(raw, key, "odds")) for key in ("home", "draw", "away", "over25", "under25")
    )
    return {
        "home": match_odds(home, draw, away, over, under, for_home=True),
        "away": match_odds(home, draw, away, over, under, for_home=False),
    }


def _team_history(raw: Any, where: str) -> History:
    """Match rows, newest first; or averages over the team's last few matches."""
    if isinstance(raw, Mapping):
        matches = int(_need(raw, "matches", where))
        return TeamSummary(
            float(_need(raw, "made_per_match", where)),
            float(_need(raw, "conceded_per_match", where)),
            matches,
            int(raw.get("home_matches", matches // 2)),
        )
    try:
        return [TeamMatch(float(made), float(lost), bool(home)) for made, lost, home in raw]
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"{where} must be rows of [made, conceded, at_home], newest first, or "
            "{made_per_match, conceded_per_match, matches, home_matches}"
        ) from error


def team_means(request: Mapping[str, Any], constants: Constants) -> dict[str, dict[str, TeamMean]]:
    """Expected count per side and stat, for every stat with a league average given."""
    teams = _need(request, "teams", "the request")
    odds = _odds(request)
    out: dict[str, dict[str, TeamMean]] = {side: {} for side in SIDES}
    for side in SIDES:
        team, opponent = _need(teams, side, "teams"), _need(teams, _other(side), "teams")
        for stat, league_avg in team.get("league_avg", {}).items():
            if stat not in constants.team:
                raise ValueError(f"unknown team stat {stat!r}; expected {sorted(constants.team)}")
            out[side][stat] = team_mean(
                float(league_avg),
                side == "home",
                _team_history(team.get("history", {}).get(stat, []), f"teams.{side}.history"),
                _team_history(
                    opponent.get("history", {}).get(stat, []), f"teams.{_other(side)}.history"
                ),
                constants.team[stat],
                odds[side] if odds else None,
            )
    return out


def _line_prices(dist: Pmf, lines: Sequence[float]) -> LinePrices:
    prices: LinePrices = {}
    for line in lines:
        chance = p_over(dist, float(line))
        prices[str(float(line))] = {
            "p_over": _round(chance),
            "fair_over": _round(fair_odds(chance)) if chance > 0 else None,
            "fair_under": _round(fair_odds(1 - chance)) if chance < 1 else None,
        }
    return prices


def _team_output(
    request: Mapping[str, Any], means: TeamMeans, constants: Constants
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for side in SIDES:
        lines = request["teams"][side].get("lines", {})
        out[side] = {}
        for stat, result in means[side].items():
            dispersion = constants.team[stat].dispersion
            out[side][stat] = {
                "mean": _round(result.mean),
                "mean_without_odds": _round(result.base),
                "used_match_odds": result.used_odds,
                "dispersion": dispersion,
                "security": constants.team[stat].security,
                "lines": _line_prices(pmf(result.mean, dispersion), lines.get(stat, [])),
            }
    return out


def _factor(
    stat: str,
    side: str,
    request: Mapping[str, Any],
    means: TeamMeans,
    constants: Constants,
) -> tuple[float, list[str]]:
    """How far this match lifts or lowers the player's rate, and any warnings."""
    driver = constants.drivers.get(stat)
    if driver is None:
        season = request["teams"][_other(side)].get("opponent_ratios", {}).get(stat)
        if not season:
            return 1.0, [f"no opponent figure for {stat}; no match adjustment applied"]
        shrunk = shrink_ratio(
            float(_need(season, "ratio", "opponent_ratios")),
            float(_need(season, "matches", "opponent_ratios")),
            SEASON_RATIO_SHRINK_K,
        )
        return match_factor(opponent_ratio=shrunk), []
    result = means[side if driver.view == "own" else _other(side)].get(driver.team_stat)
    if result is None:
        return 1.0, [f"no team {driver.team_stat} data; no match adjustment applied to {stat}"]
    warnings = [] if result.used_odds else ["no match odds given; averages only"]
    raw = result.match_factor if driver.view == "own" else result.opponent_view_factor
    return match_factor(odds_multiplier=raw), warnings


def _history(rows: Sequence[Sequence[Any]], where: str) -> list[PlayerMatch]:
    try:
        return [PlayerMatch(float(m), float(c), bool(started)) for m, c, started in rows]
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"{where} must be rows of [minutes, count, started], newest first"
        ) from error


@dataclass(frozen=True)
class _Pricing:
    """Everything needed to price one stat for one player under any rule."""

    position: str
    rate: PlayerRate
    factor: float
    per90: float
    bench_per90: float
    replacement_per90: float
    named_replacement: bool
    dispersion: float
    minutes: MinutesDist
    p_appear: float
    bench_dist: MinutesDist


def _pricing(
    player: Mapping[str, Any],
    stat: str,
    block: Mapping[str, Any],
    factor: float,
    constants: Constants,
) -> _Pricing:
    stat_constants = constants.player[stat]
    position = position_group(str(_need(player, "position", "a player")))
    last = block.get("last_season") or {}
    rate = player_rate(
        position,
        _history(block.get("history", []), f"{player.get('name')}.{stat}.history"),
        stat_constants,
        float(last.get("minutes", 0.0)),
        float(last.get("count", 0.0)),
        bool(player.get("penalty_taker", False)),
    )
    per90 = rate.per90 * factor
    named = (player.get("replacement") or {}).get(stat)
    table_rate = stat_constants.replacement_per90.get(position, 0.0) * factor
    p_appear, bench_dist = bench_minutes(position, constants.minutes)
    return _Pricing(
        position=position,
        rate=rate,
        factor=factor,
        per90=per90,
        bench_per90=per90 * stat_constants.sub_multiplier.get(position, 1.0),
        replacement_per90=float(named) if named is not None else table_rate,
        named_replacement=named is not None,
        dispersion=stat_constants.dispersion,
        minutes=starter_minutes(
            position,
            constants.minutes,
            int(player.get("starts", 0)),
            int(player.get("full_matches", 0)),
        ),
        p_appear=p_appear,
        bench_dist=bench_dist,
    )


def _by_status(
    rule: Rule, status: str, p_start: float, started: Pmf, bench: Pmf, p_appear: float
) -> Pmf | None:
    """Pick or mix the started and from-the-bench distributions; None means void."""
    if status == "starter":
        return started
    if rule.needs_start:
        return None if status == "bench" else started
    if status == "bench":
        return bench
    return any_part(p_start, started, p_appear, bench)


def _count(pricing: _Pricing, rule: Rule, status: str, p_start: float) -> Pmf | None:
    if rule.carries_over:
        started = carry_over(
            pricing.per90, pricing.minutes, pricing.dispersion, pricing.replacement_per90
        )
    else:
        started = must_start(pricing.per90, pricing.minutes, pricing.dispersion)
    bench = must_start(pricing.bench_per90, pricing.bench_dist, pricing.dispersion)
    return _by_status(rule, status, p_start, started, bench, pricing.p_appear)


def _card_in_spell(
    per90: float, played: float, dispersion: float, table: Sequence[float], level: float
) -> float:
    """Card chance over a spell; the no-foul chance is scaled down for short spells."""
    scaled = (table[0] * played / FULL_MATCH, *table[1:])
    return card_chance(pmf(per90 * played / FULL_MATCH, dispersion), scaled, level)


def _card_chance(
    pricing: _Pricing,
    minutes: MinutesDist,
    per90: float,
    table: Sequence[float],
    level: float,
    carry: bool,
) -> float:
    total = 0.0
    for played, prob in zip(minutes.minutes, minutes.probs, strict=True):
        own = _card_in_spell(per90, played, pricing.dispersion, table, level)
        if carry and played < FULL_MATCH:
            rest = _card_in_spell(
                pricing.replacement_per90, FULL_MATCH - played, pricing.dispersion, table, level
            )
            own = either_carded(own, rest)
        total += prob * own
    return total


def _card_level(request: Mapping[str, Any], constants: Constants) -> tuple[float, list[str]]:
    """Card level of this league and referee against the measured reference."""
    league = request.get("league_cards_per_game")
    if league is None:
        return 1.0, ["no league card level given; reference level assumed"]
    level = float(league) / constants.cards.reference_cards_per_game
    referee = request.get("referee")
    if not referee:
        return level, ["no referee given; league card level only"]
    factor = referee_factor(
        float(_need(referee, "cards_per_game", "referee")),
        float(_need(referee, "games", "referee")),
        float(league),
        constants.cards.referee_shrink_k,
    )
    return level * factor, []


def _yes_no(chance: float) -> Pmf:
    return np.array([1.0 - chance, chance], dtype=np.float64)


def _card(
    pricing: _Pricing, rule: Rule, status: str, p_start: float, level: float, constants: Constants
) -> Pmf | None:
    if pricing.position not in constants.cards.given_fouls:
        raise ValueError(f"no card table for position {pricing.position!r}")
    table = constants.cards.given_fouls[pricing.position]
    started = _card_chance(pricing, pricing.minutes, pricing.per90, table, level, rule.carries_over)
    bench = _card_chance(pricing, pricing.bench_dist, pricing.bench_per90, table, level, False)
    return _by_status(rule, status, p_start, _yes_no(started), _yes_no(bench), pricing.p_appear)


def _rules_for(
    player: Mapping[str, Any], stat: str, request: Mapping[str, Any], constants: Constants
) -> dict[str, dict[str, str]]:
    competition = str(_need(request, "competition", "the request"))
    overrides = player.get("rules", {})
    out = {}
    for bookmaker in request.get("bookmakers", DEFAULT_BOOKMAKERS):
        override = overrides.get(bookmaker, {}).get(stat)
        rule, source = lookup_rule(bookmaker, competition, stat, constants.rules, override)
        out[bookmaker] = {"rule": rule.value, "rule_source": source}
    return out


def _status(player: Mapping[str, Any]) -> tuple[str, str, float]:
    side = str(_need(player, "team", "a player"))
    status = str(player.get("status", "starter"))
    if side not in SIDES or status not in STATUSES:
        raise ValueError(f"player team must be one of {SIDES} and status one of {STATUSES}")
    if status != "unconfirmed":
        return side, status, 1.0
    return side, status, float(_need(player, "p_start", "an unconfirmed player"))


def _price_stat(
    player: Mapping[str, Any],
    stat: str,
    request: Mapping[str, Any],
    means: TeamMeans,
    constants: Constants,
) -> dict[str, Any]:
    side, status, p_start = _status(player)
    is_card = stat == CARD
    rate_stat = CARD_RATE_STAT if is_card else stat
    if rate_stat not in constants.player:
        raise ValueError(
            f"unknown player stat {stat!r}; expected card or {sorted(constants.player)}"
        )
    block = player["stats"][stat] or {}
    source = player["stats"].get(CARD_RATE_STAT) or block if is_card else block
    factor, warnings = _factor(rate_stat, side, request, means, constants)
    judgement = float(block.get("mechanism_factor", 1.0))
    if judgement != 1.0:
        factor = match_factor(odds_multiplier=factor, opponent_ratio=judgement)
        warnings = [*warnings, f"mechanism factor {judgement} applied; untested judgement"]
    pricing = _pricing(player, rate_stat, source, factor, constants)
    by_bookmaker = _rules_for(player, stat, request, constants)
    level, level_warnings = _card_level(request, constants) if is_card else (1.0, [])
    lines = CARD_LINES if is_card else block.get("lines", DEFAULT_LINES)
    prices: dict[str, LinePrices | str] = {}
    for rule in sorted({Rule(entry["rule"]) for entry in by_bookmaker.values()}):
        dist = (
            _card(pricing, rule, status, p_start, level, constants)
            if is_card
            else _count(pricing, rule, status, p_start)
        )
        prices[rule.value] = VOID_IF_BENCHED if dist is None else _line_prices(dist, lines)
    if not pricing.named_replacement and any(Rule(name).carries_over for name in prices):
        warnings = [*warnings, "replacement unknown; position-average substitute rate used"]
    return {
        "per90": _round(pricing.rate.per90),
        "own_per90": _round(pricing.rate.own_per90),
        "prior_per90": _round(pricing.rate.prior_per90),
        "sample_90s": _round(pricing.rate.exposure_90s),
        "match_factor": _round(factor),
        "mean_minutes_if_starts": _round(pricing.minutes.mean),
        "chance_of_finishing": _round(pricing.minutes.p_full),
        "security": constants.cards.security if is_card else constants.player[stat].security,
        "prices": prices,
        "by_bookmaker": by_bookmaker,
        "warnings": [*warnings, *level_warnings],
    }


def price_match(request: Mapping[str, Any], constants: Constants) -> dict[str, Any]:
    """Fair prices for every team line and player line asked for in one match."""
    means = team_means(request, constants)
    players = []
    for player in request.get("players", []):
        stats = _need(player, "stats", f"player {player.get('name')!r}")
        players.append(
            {
                "name": player.get("name"),
                "team": player.get("team"),
                "status": player.get("status", "starter"),
                "stats": {
                    stat: _price_stat(player, stat, request, means, constants) for stat in stats
                },
            }
        )
    return {
        "constants_version": constants.version,
        "constants_generated": constants.generated,
        "assumptions": {
            "one_sided_margin": constants.assumptions.one_sided_margin,
            "p_appear_if_benched": constants.assumptions.p_appear_if_benched,
        },
        "teams": _team_output(request, means, constants),
        "players": players,
    }
