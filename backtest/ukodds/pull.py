"""Which calls a set of finished matches needs, and making them.

For each match: the full-package snapshot at or before each chosen time before
kick-off (2 requests each). Times are sent in UTC whatever zone the kick-off
was given in. Endpoints as the vendor's historical odds page shows them (read
9 December 2026); the parameters are checked on the first real call.

Whoever reads a snapshot must still check the capture time it reports is
before kick-off: "at or before" is the vendor's promise, not checked here.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import MappingProxyType
from typing import Any

from backtest.ukodds.client import ApiError, Client, KnownMissing

LOG = logging.getLogger("backtest.ukodds.pull")

OFFSETS = (24.0, 3.0, 40 / 60)  # hours before kick-off: day before, before line-ups, after
FULL_PACKAGE_COST = 2
FAILURES_IN_A_ROW = 5
EVENT_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


@dataclass(frozen=True)
class Event:
    event_id: str
    kick_off: datetime

    def __post_init__(self) -> None:
        if not EVENT_ID.match(self.event_id):
            raise ValueError(f"not an event id: {self.event_id!r}")
        if self.kick_off.tzinfo is None:
            raise ValueError(f"kick-off for {self.event_id} must carry a time zone")


@dataclass(frozen=True)
class Call:
    path: str
    params: Mapping[str, Any] = field(default_factory=dict)
    cost: int = 1

    def __post_init__(self) -> None:
        object.__setattr__(self, "params", MappingProxyType(dict(self.params)))


def _stamp(moment: datetime) -> str:
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _calls(event: Event, offsets: Sequence[float]) -> list[Call]:
    path = f"/v1/history/football/events/{event.event_id}/snapshot"
    return [
        Call(
            path,
            {
                "captured_at": _stamp(event.kick_off - timedelta(hours=hours)),
                "match": "at_or_before",
                "package": "full",
                "odds_format": "decimal",
            },
            FULL_PACKAGE_COST,
        )
        for hours in offsets
    ]


def plan(events: Iterable[Event], offsets: Sequence[float] = OFFSETS) -> list[Call]:
    """Every call the matches need, match by match."""
    if any(hours <= 0 for hours in offsets):
        raise ValueError("every snapshot must be before kick-off")
    return [call for event in events for call in _calls(event, offsets)]


def cost(calls: Iterable[Call]) -> int:
    return sum(call.cost for call in calls)


def run(calls: Sequence[Call], api: Client) -> list[Path | None]:
    """Make each call not already made; a failed call is logged and leaves None.

    A refused key or a spent budget stops the run (those errors pass through),
    and so do several paid failures in a row, so a broken feed is not paid for.
    A call already known to have nothing behind it is skipped at no cost.
    """
    saved: list[Path | None] = []
    failures = 0
    for call in calls:
        try:
            saved.append(api.get(call.path, call.params, call.cost))
            failures = 0
        except KnownMissing as error:
            LOG.info("%s", error)
            saved.append(None)
        except ApiError as error:
            LOG.warning("%s", error)
            saved.append(None)
            failures += 1
            if failures >= FAILURES_IN_A_ROW:
                raise ApiError(f"{failures} calls in a row failed; stopping the pull") from error
    return saved
