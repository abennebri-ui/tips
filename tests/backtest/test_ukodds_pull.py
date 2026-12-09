"""The pull plan: the calls a set of finished matches needs, and resuming a pull."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta, timezone

import pytest

from backtest.ukodds import client, pull
from backtest.ukodds.client import Client, Response, Settings

pytestmark = pytest.mark.unit

KICK_OFF = datetime(2026, 12, 6, 15, 0, tzinfo=UTC)


def test_each_match_gets_a_full_snapshot_at_every_offset() -> None:
    calls = pull.plan([pull.Event("E1", KICK_OFF)], offsets=(24.0, 3.0, 2 / 3))

    assert [call.path for call in calls] == ["/v1/history/football/events/E1/snapshot"] * 3
    assert [call.params["captured_at"] for call in calls] == [
        "2026-12-05T15:00:00Z",
        "2026-12-06T12:00:00Z",
        "2026-12-06T14:20:00Z",
    ]
    assert calls[0].params["package"] == "full" and calls[0].params["match"] == "at_or_before"
    assert all(call.cost == 2 for call in calls)


def test_a_kick_off_in_another_zone_is_sent_in_utc() -> None:
    summer = datetime(2026, 8, 15, 15, 0, tzinfo=timezone(timedelta(hours=1)))

    calls = pull.plan([pull.Event("E1", summer)], offsets=(2 / 3,))

    assert calls[0].params["captured_at"] == "2026-08-15T13:20:00Z"


def test_a_snapshot_after_kick_off_cannot_be_planned() -> None:
    with pytest.raises(ValueError, match="before kick-off"):
        pull.plan([pull.Event("E1", KICK_OFF)], offsets=(1.0, 0.0))


def test_a_planned_call_cannot_be_changed_afterwards() -> None:
    call = pull.plan([pull.Event("E1", KICK_OFF)], offsets=(1.0,))[0]

    with pytest.raises(TypeError):
        call.params["captured_at"] = "2030-01-01T00:00:00Z"  # type: ignore[index]


def test_the_plan_says_what_it_will_cost_before_anything_is_spent() -> None:
    events = [pull.Event(f"E{i}", KICK_OFF) for i in range(150)]

    assert pull.cost(pull.plan(events, offsets=pull.OFFSETS)) == 150 * 6


def test_a_kick_off_without_a_time_zone_is_refused() -> None:
    with pytest.raises(ValueError, match="time zone"):
        pull.Event("E1", datetime(2026, 12, 6, 15, 0))


def test_an_event_id_that_could_change_the_path_is_refused() -> None:
    with pytest.raises(ValueError, match="event id"):
        pull.Event("../../v1/account", KICK_OFF)


def test_running_a_plan_twice_spends_requests_only_once(tmp_path) -> None:
    answers = iter([Response(200, "{}")] * 3)
    api = Client(
        Settings(root=tmp_path, budget=20, backoff=0.0),
        transport=lambda *args: next(answers),
        sleep=lambda _: None,
    )
    calls = pull.plan([pull.Event("E1", KICK_OFF)], offsets=(24.0, 3.0, 2 / 3))

    first = pull.run(calls, api)
    second = pull.run(calls, api)

    assert api.used == 6
    assert first == second
    assert len(first) == 3


def test_a_failed_call_is_reported_and_the_rest_still_run(tmp_path) -> None:
    answers = iter([Response(500, "oops"), Response(200, "{}"), Response(200, "{}")])
    api = Client(
        Settings(root=tmp_path, budget=20, retries=0, backoff=0.0),
        transport=lambda *args: next(answers),
        sleep=lambda _: None,
    )
    calls = pull.plan([pull.Event("E1", KICK_OFF)], offsets=(24.0, 3.0, 1.0))

    saved = pull.run(calls, api)

    assert saved[0] is None and saved[1] is not None and saved[2] is not None


def _api(tmp_path, *answers: Response) -> Client:
    queue = iter(answers)
    return Client(
        Settings(root=tmp_path, budget=100, retries=0, backoff=0.0),
        transport=lambda *args: next(queue),
        sleep=lambda _: None,
    )


def test_a_refused_key_stops_the_whole_pull(tmp_path) -> None:
    api = _api(tmp_path, Response(401, "no"))
    calls = pull.plan([pull.Event("E1", KICK_OFF)])

    with pytest.raises(client.Refused):
        pull.run(calls, api)
    assert api.used == 2


def test_several_paid_failures_in_a_row_stop_the_pull(tmp_path) -> None:
    api = _api(tmp_path, *[Response(500, "down")] * 5)
    events = [pull.Event(f"E{i}", KICK_OFF) for i in range(3)]

    with pytest.raises(client.ApiError, match="5 calls in a row"):
        pull.run(pull.plan(events), api)
    assert api.used == 10


def test_calls_known_to_have_nothing_are_skipped_free_and_do_not_stop_the_pull(tmp_path) -> None:
    events = [pull.Event(f"E{i}", KICK_OFF) for i in range(2)]
    calls = pull.plan(events)
    first = _api(tmp_path, *[Response(404, "none")] * 4, Response(200, "{}"), Response(200, "{}"))
    pull.run(calls, first)

    again = _api(tmp_path)
    saved = pull.run(calls, again)

    assert saved[:4] == [None] * 4 and saved[4] is not None
    assert again.used == first.used == 12


@pytest.mark.parametrize(
    ("minutes_before", "expected"),
    [(40, True), (45, True), (60, True), (61, False), (91, False), (39, False)],
)
def test_the_last_snapshot_counts_only_between_forty_and_sixty_minutes_out(
    minutes_before, expected
) -> None:
    captured = KICK_OFF - timedelta(minutes=minutes_before)

    assert pull.counts(40 / 60, KICK_OFF, captured) is expected


def test_the_earlier_snapshots_allow_a_wider_gap() -> None:
    assert pull.counts(3.0, KICK_OFF, KICK_OFF - timedelta(hours=3, minutes=59))
    assert not pull.counts(3.0, KICK_OFF, KICK_OFF - timedelta(hours=4, minutes=1))
    assert pull.counts(24.0, KICK_OFF, KICK_OFF - timedelta(hours=26))


def test_an_offset_without_a_rule_is_refused() -> None:
    with pytest.raises(ValueError, match="no lag rule"):
        pull.counts(2.0, KICK_OFF, KICK_OFF - timedelta(hours=2))


def test_the_snapshot_call_sends_only_parameters_the_api_lists() -> None:
    call = pull.plan([pull.Event("E1", KICK_OFF)], offsets=(1.0,))[0]

    assert set(call.params) == {"captured_at", "match", "package"}


def _page(page: int, total: int, *rows: tuple[str, str, str]) -> Response:
    events = [{"event_id": e, "league_name": league, "kickoff_utc": ko} for e, league, ko in rows]
    return Response(
        200, json.dumps({"meta": {"page": page, "total_pages": total}, "events": events})
    )


def test_events_are_read_across_pages_and_kept_to_the_exact_league(tmp_path) -> None:
    api = _api(
        tmp_path,
        _page(
            1,
            2,
            ("E2", "English Premier League", "2026-12-06T16:30:00Z"),
            ("X1", "Armenia Premier League", "2026-12-06T12:00:00Z"),
        ),
        _page(2, 2, ("E1", "English Premier League", "2026-12-06T14:00:00Z")),
    )

    found = pull.events(api, "2026-12-06", "2026-12-06")

    assert [event.event_id for event in found] == ["E1", "E2"]
    assert found[0].kick_off == KICK_OFF.replace(hour=14)
