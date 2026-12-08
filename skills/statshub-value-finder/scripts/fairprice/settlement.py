"""One fair price per settlement rule.

Two things differ between bookmakers and markets:

  whose count      the player's own, or his own plus his replacement's after he
                   goes off (Super Sub at Sky Bet and Paddy Power, the
                   equivalent at Bet365), called carry-over here
  if he is benched void unless he starts, or live as soon as he plays at all

That gives four rules. Which one a bookmaker applies to a market is looked up
in a table holding the owner-reported coverage. The market's own marking on the
day overrides the table.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum

from fairprice.counts import Pmf, convolve, mix, pmf
from fairprice.minutes import FULL_MATCH, MinutesDist


class Rule(str, Enum):  # noqa: UP042 - StrEnum needs Python 3.11; the skill runs on 3.10
    MUST_START = "must_start"
    ANY_PART = "any_part"
    CARRY_OVER_MUST_START = "carry_over_must_start"
    CARRY_OVER_ANY_PART = "carry_over_any_part"

    @property
    def carries_over(self) -> bool:
        return self in (Rule.CARRY_OVER_MUST_START, Rule.CARRY_OVER_ANY_PART)

    @property
    def needs_start(self) -> bool:
        return self in (Rule.MUST_START, Rule.CARRY_OVER_MUST_START)


@dataclass(frozen=True)
class RuleEntry:
    """One line of the coverage table; "*" matches anything."""

    bookmaker: str
    competition: str
    market: str
    rule: Rule
    source: str = "owner-reported"


def _check_rate(per90: float) -> None:
    if per90 < 0:
        raise ValueError(f"rate per 90 must not be negative, got {per90!r}")


def must_start(per90: float, minutes: MinutesDist, dispersion: float) -> Pmf:
    """Distribution of the player's own count, given that he starts."""
    _check_rate(per90)
    return mix(
        [
            (prob, pmf(per90 * played / FULL_MATCH, dispersion))
            for played, prob in zip(minutes.minutes, minutes.probs, strict=True)
            if prob > 0
        ]
    )


def carry_over(
    per90: float,
    minutes: MinutesDist,
    dispersion: float,
    replacement_per90: float,
    replacement_dispersion: float | None = None,
) -> Pmf:
    """Distribution of the starter's count plus his replacement's for the rest."""
    _check_rate(per90)
    _check_rate(replacement_per90)
    sub_dispersion = dispersion if replacement_dispersion is None else replacement_dispersion
    parts = []
    for played, prob in zip(minutes.minutes, minutes.probs, strict=True):
        if prob <= 0:
            continue
        own = pmf(per90 * played / FULL_MATCH, dispersion)
        rest = pmf(replacement_per90 * (FULL_MATCH - played) / FULL_MATCH, sub_dispersion)
        parts.append((prob, convolve(own, rest)))
    return mix(parts)


def any_part(p_start: float, starter: Pmf, p_appear_if_benched: float, bench: Pmf) -> Pmf:
    """Distribution of his own count given that he takes some part in the match.

    Before lineups a bet under this rule is live whether he starts or comes off
    the bench, and is refunded only if he never plays, so the fair price is
    conditional on playing.
    """
    for name, value in (("p_start", p_start), ("p_appear_if_benched", p_appear_if_benched)):
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be between 0 and 1, got {value!r}")
    from_bench = (1.0 - p_start) * p_appear_if_benched
    takes_part = p_start + from_bench
    if takes_part <= 0:
        raise ValueError("the player has no chance of taking part; the bet would be void")
    return mix([(p_start / takes_part, starter), (from_bench / takes_part, bench)])


def lookup_rule(
    bookmaker: str,
    competition: str,
    market: str,
    table: Sequence[RuleEntry],
    override: Rule | str | None = None,
) -> tuple[Rule, str]:
    """The rule to assume and where it came from. First matching line wins."""
    if override is not None:
        return Rule(override), "stated on the market"
    for entry in table:
        if (
            entry.bookmaker.lower() == bookmaker.lower()
            and entry.competition.lower() in ("*", competition.lower())
            and entry.market.lower() in ("*", market.lower())
        ):
            return entry.rule, entry.source
    raise ValueError(
        f"no settlement rule on record for {bookmaker!r}, {competition!r}, {market!r}; "
        "state the rule shown on the market"
    )
