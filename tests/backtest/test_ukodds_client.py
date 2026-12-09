"""The UK Odds API client: raw responses to disk first, a request budget, retries."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from backtest.ukodds import client
from backtest.ukodds.client import Client, Response, Settings

pytestmark = pytest.mark.unit


class FakeTransport:
    """Answers each call with the next canned response and records what was asked."""

    def __init__(self, *answers: Response) -> None:
        self.answers = list(answers)
        self.calls: list[tuple[str, dict, dict]] = []

    def __call__(self, url: str, params: dict, headers: dict, timeout: float) -> Response:
        self.calls.append((url, dict(params), dict(headers)))
        return self.answers.pop(0)


def _client(tmp_path: Path, *answers: Response, budget: int = 10) -> tuple[Client, FakeTransport]:
    transport = FakeTransport(*answers)
    settings = Settings(root=tmp_path, budget=budget, retries=3, backoff=0.0)
    return Client(settings, transport=transport, sleep=lambda _: None), transport


def test_a_response_is_written_to_disk_before_anything_reads_it(tmp_path) -> None:
    api, _ = _client(tmp_path, Response(200, '{"data": [1]}'))

    path = api.get("/v1/football/events", {"schedule_date": "2026-12-06"})

    assert client.read(path) == {"data": [1]}
    assert path.name.endswith(".json.gz")
    assert path.is_relative_to(tmp_path / "raw")
    files = client.Files.of(tmp_path, "/v1/football/events", {"schedule_date": "2026-12-06"})
    meta = json.loads(files.meta.read_text(encoding="utf-8"))
    assert meta["path"] == "/v1/football/events" and meta["status"] == 200
    assert not list(tmp_path.rglob("*.part"))


def test_the_key_header_carries_a_placeholder_the_proxy_replaces(tmp_path) -> None:
    api, transport = _client(tmp_path, Response(200, "{}"))

    api.get("/v1/football/events", {})

    url, _, headers = transport.calls[0]
    assert url == "https://api.ukoddsapi.com/v1/football/events"
    assert headers[client.KEY_HEADER] == client.PLACEHOLDER_KEY


def test_a_call_already_on_disk_is_not_made_again(tmp_path) -> None:
    api, transport = _client(tmp_path, Response(200, "{}"))

    first = api.get("/v1/football/events", {"page": 1})
    again = api.get("/v1/football/events", {"page": 1})

    assert first == again and len(transport.calls) == 1 and api.used == 1


def test_different_parameters_are_different_files(tmp_path) -> None:
    api, _ = _client(tmp_path, Response(200, "{}"), Response(200, "{}"))

    assert api.get("/v1/x", {"page": 1}) != api.get("/v1/x", {"page": 2})


def test_busy_and_server_errors_are_retried_then_succeed(tmp_path) -> None:
    api, transport = _client(
        tmp_path, Response(429, "slow down"), Response(503, "busy"), Response(200, "{}")
    )

    api.get("/v1/x", {})

    assert len(transport.calls) == 3 and api.used == 3


def test_retries_run_out_with_the_last_status_named(tmp_path) -> None:
    api, _ = _client(tmp_path, *[Response(503, "busy")] * 4)

    with pytest.raises(client.ApiError, match="503"):
        api.get("/v1/x", {})


@pytest.mark.parametrize("status", [401, 403])
def test_a_refused_key_stops_at_once_without_retrying(tmp_path, status) -> None:
    api, transport = _client(tmp_path, Response(status, '{"error": "plan_restricted"}'))

    with pytest.raises(client.Refused, match="key or plan"):
        api.get("/v1/x", {})
    assert len(transport.calls) == 1


def test_a_failed_call_leaves_no_body_behind(tmp_path) -> None:
    api, _ = _client(tmp_path, Response(400, "bad request"))

    with pytest.raises(client.ApiError, match="400"):
        api.get("/v1/x", {})
    assert not (tmp_path / "raw").exists()


def test_a_saved_body_with_a_constant_no_feed_should_send_is_refused_on_reading(tmp_path) -> None:
    import gzip

    body = tmp_path / "x.json.gz"
    body.write_bytes(gzip.compress(b"[Infinity]"))

    with pytest.raises(ValueError, match="not allowed"):
        client.read(body)


def test_nothing_there_is_remembered_and_not_paid_for_twice(tmp_path) -> None:
    api, transport = _client(tmp_path, Response(404, "no capture before then"))

    with pytest.raises(client.ApiError, match="404"):
        api.get("/v1/x", {"at": 1})
    with pytest.raises(client.KnownMissing, match="nothing there"):
        api.get("/v1/x", {"at": 1})
    assert len(transport.calls) == 1 and api.used == 1


def test_the_budget_stops_a_call_that_would_go_over_it(tmp_path) -> None:
    api, transport = _client(tmp_path, Response(200, "{}"), budget=3)
    api.get("/v1/a", {}, cost=2)

    with pytest.raises(client.BudgetExceeded, match="budget of 3"):
        api.get("/v1/b", {}, cost=2)
    assert len(transport.calls) == 1


def test_a_body_that_is_not_json_is_refused(tmp_path) -> None:
    api, _ = _client(tmp_path, Response(200, "<html>login</html>"))

    with pytest.raises(client.ApiError, match="not usable JSON"):
        api.get("/v1/x", {})


def test_a_path_must_be_an_api_path(tmp_path) -> None:
    api, _ = _client(tmp_path)

    with pytest.raises(ValueError, match="must start with /v1/"):
        api.get("https://elsewhere.example/v1/x", {})


def test_the_budget_counts_every_run_that_shares_the_folder(tmp_path) -> None:
    first, _ = _client(tmp_path, Response(200, "{}"), budget=3)
    first.get("/v1/a", {}, cost=2)
    second, transport = _client(tmp_path, Response(200, "{}"), budget=3)

    with pytest.raises(client.BudgetExceeded, match="2 requests used"):
        second.get("/v1/b", {}, cost=2)
    assert second.used == 2 and not transport.calls


def test_a_damaged_ledger_is_refused(tmp_path) -> None:
    (tmp_path / "spent.json").write_text('{"requests": -4}', encoding="utf-8")

    with pytest.raises(ValueError, match="request count"):
        _client(tmp_path)


def test_a_network_failure_is_retried_like_a_busy_server(tmp_path) -> None:
    api, transport = _client(tmp_path, Response(0, "ConnectTimeout"), Response(200, "{}"))

    api.get("/v1/x", {})

    assert len(transport.calls) == 2


@pytest.mark.parametrize("cost", [0, -1, 1.5, True])
def test_a_call_must_cost_at_least_one_whole_request(tmp_path, cost) -> None:
    api, _ = _client(tmp_path)

    with pytest.raises(ValueError, match="at least 1"):
        api.get("/v1/x", {}, cost=cost)


def test_credentials_are_never_sent_or_saved_as_parameters(tmp_path) -> None:
    api, _ = _client(tmp_path)

    with pytest.raises(ValueError, match="credentials"):
        api.get("/v1/x", {"api_key": "abc"})


@pytest.mark.parametrize("body", ["[NaN]", "[" * 100_000 + "]" * 100_000])
def test_json_a_price_feed_should_never_send_is_refused(tmp_path, body) -> None:
    api, _ = _client(tmp_path, Response(200, body))

    with pytest.raises(client.ApiError, match="not usable JSON"):
        api.get("/v1/x", {})


def test_error_messages_are_short_and_hide_anything_like_a_key(tmp_path) -> None:
    api, _ = _client(tmp_path, Response(401, "bad key abcdefghijklmnopqrstuvwxyz0123 " + "x" * 500))

    with pytest.raises(client.Refused) as refused:
        api.get("/v1/x", {})
    assert "abcdefghijklmnopqrstuvwxyz0123" not in str(refused.value)
    assert len(str(refused.value)) < 300


def test_paths_that_differ_only_in_how_they_split_are_different_files(tmp_path) -> None:
    one = client.Files.of(tmp_path, "/v1/a__b", {})
    two = client.Files.of(tmp_path, "/v1/a/b", {})

    assert one.body != two.body


@pytest.mark.parametrize("field", ["budget", "retries", "backoff"])
def test_settings_cannot_be_negative(tmp_path, field) -> None:
    with pytest.raises(ValueError, match="cannot be negative"):
        Settings(root=tmp_path, **{field: -1})
