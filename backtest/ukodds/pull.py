"""Which calls a set of finished matches needs, and making them.

For each match: the full-package snapshot at or before each chosen time before
kick-off (2 requests each). Times are sent in UTC whatever zone the kick-off
was given in. Endpoints as the vendor's historical odds page shows them (read
9 December 2026); the parameters are checked on the first real call.

A snapshot reports the capture it resolved to, which can be well before the
time asked for: early in the season captures were about hourly. ``counts``
decides, by a rule fixed before the pull (9 December 2026), whether a
snapshot stands for its offset: captured before kick-off and no more than
``MAX_LAG`` before the time asked for. For the 40-minute snapshot that means
40 to 60 minutes before kick-off, after line-ups are normally out.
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

from backtest.ukodds.client import ApiError, Client, KnownMissing, read

LOG = logging.getLogger("backtest.ukodds.pull")

OFFSETS = (24.0, 3.0, 40 / 60)  # hours before kick-off: day before, before line-ups, after
MAX_LAG = {24.0: timedelta(hours=3), 3.0: timedelta(hours=1), 40 / 60: timedelta(minutes=20)}
FULL_PACKAGE_COST = 2
FAILURES_IN_A_ROW = 5
LEAGUE = "English Premier League"
MAX_PAGES = 50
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


def counts(hours: float, kick_off: datetime, captured: datetime) -> bool:
    """Whether a snapshot captured at ``captured`` stands for ``hours`` before kick-off."""
    if hours not in MAX_LAG:
        raise ValueError(f"no lag rule for a snapshot {hours} hours before kick-off")
    if kick_off.tzinfo is None or captured.tzinfo is None:
        raise ValueError("kick-off and capture times must carry a time zone")
    asked = kick_off - timedelta(hours=hours)
    return asked - MAX_LAG[hours] <= captured <= asked and captured < kick_off


def _event(row: Mapping[str, Any]) -> Event:
    kick_off = datetime.fromisoformat(str(row["kickoff_utc"]).replace("Z", "+00:00"))
    return Event(str(row["event_id"]), kick_off)


def events(api: Client, start: str, end: str, league: str = LEAGUE) -> list[Event]:
    """Every event in one league between two dates, inclusive, read page by page.

    The API's league filter matches a substring, so the exact name is checked here.
    Listing events costs nothing at the vendor; the client still counts each page.
    """
    found: list[Event] = []
    for page in range(1, MAX_PAGES + 1):
        params = {
            "from": start,
            "to": end,
            "league": league,
            "tz": "UTC",
            "per_page": 200,
            "page": page,
        }
        body = read(api.get("/v1/football/events", params))
        found += [_event(row) for row in body["events"] if row.get("league_name") == league]
        if page >= int(body["meta"]["total_pages"]):
            return sorted(found, key=lambda event: (event.kick_off, event.event_id))
    raise ApiError(f"more than {MAX_PAGES} pages of events; narrow the dates")
