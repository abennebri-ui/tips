"""A small client for the UK Odds API that writes every response to disk first.

The key is never in this code or on disk. The request carries a placeholder in
the ``X-Api-Key`` header and the session's network proxy puts the real key in
its place (it was entered through the secure credential form).

Each response body is saved as it came, before anything parses it beyond a
check that it is JSON, so a pull can be re-read without spending requests again
and an interrupted pull resumes where it stopped. Files are written whole or
not at all. Under the root:

  raw/<path>/<hash>.json.gz   the body, gzipped (a full snapshot is ~4 MB raw)
  meta/<path>/<hash>.json     what was asked, the status, when
  missing/<path>/<hash>.json  the API said there is nothing (404); not asked again
  spent.json                  requests spent across every run, against the budget

The body is the vendor's data and is treated as untrusted: it is only ever
decoded as JSON.

Vendor facts used here (ukoddsapi.com, read 9 December 2026; untested until
the first call): base URL ``https://api.ukoddsapi.com``, key in ``X-Api-Key``,
5,000 requests an hour on the Pro plan, a full-package call costs 2.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

BASE_URL = "https://api.ukoddsapi.com"
KEY_HEADER = "X-Api-Key"
PLACEHOLDER_KEY = "set-by-proxy"
API_PREFIX = "/v1/"
NETWORK_FAILURE = 0  # the status a transport reports when no answer came back
RETRY_STATUSES = frozenset({NETWORK_FAILURE, 429, 500, 502, 503, 504})
REFUSED_STATUSES = frozenset({401, 403})
NOTHING_THERE = 404
DEFAULT_ROOT = Path("data/ukodds")
MAX_BODY_CHARS = 50_000_000
BRIEF_CHARS = 160
LONG_TOKEN = re.compile(r"[A-Za-z0-9_\-]{20,}")
SECRET_PARAM = re.compile(r"key|token|secret|password", re.IGNORECASE)


class ApiError(RuntimeError):
    """One call failed; the next call may still work."""


class KnownMissing(ApiError):
    """The API said there was nothing for this call last time; it costs nothing to skip."""


class Refused(RuntimeError):
    """The key or plan was refused; no further call can work."""


class BudgetExceeded(RuntimeError):
    """A call would take the spend past the request budget."""


@dataclass(frozen=True)
class Response:
    status: int
    text: str


@dataclass(frozen=True)
class Settings:
    root: Path = DEFAULT_ROOT
    budget: int = 1500  # requests across every run sharing this root; the plan needs ~1,000
    retries: int = 4
    backoff: float = 2.0
    timeout: float = 60.0
    base_url: str = BASE_URL

    def __post_init__(self) -> None:
        if self.budget < 0 or self.retries < 0 or self.backoff < 0 or self.timeout <= 0:
            raise ValueError("budget, retries and backoff cannot be negative; timeout must be > 0")


Transport = Callable[[str, Mapping[str, Any], Mapping[str, str], float], Response]


def requests_transport(
    url: str, params: Mapping[str, Any], headers: Mapping[str, str], timeout: float
) -> Response:
    """The real transport; ``requests`` takes the proxy and CA bundle from the environment."""
    import requests

    try:
        answer = requests.get(
            url, params=dict(params), headers=dict(headers), timeout=timeout, allow_redirects=False
        )
    except requests.RequestException as error:
        return Response(NETWORK_FAILURE, type(error).__name__)
    return Response(answer.status_code, answer.text)


def brief(text: str) -> str:
    """A short, redacted excerpt of a body, safe for an error message or a log."""
    return repr(LONG_TOKEN.sub("<redacted>", text[:BRIEF_CHARS]))


def _write_whole(target: Path, text: str) -> None:
    """Write to a temporary file beside the target, then swap it in."""
    _write_bytes_whole(target, text.encode("utf-8"))


def _write_bytes_whole(target: Path, data: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    part.write_bytes(data)
    os.replace(part, target)


def read(body: Path) -> Any:
    """A saved body, decoded. The only way bodies should be read."""
    return json.loads(
        gzip.decompress(body.read_bytes()).decode("utf-8"), parse_constant=_reject_constant
    )


def _reject_constant(name: str) -> float:
    raise ValueError(f"{name} is not allowed in a price feed")


def _check_json(path: str, text: str) -> None:
    if len(text) > MAX_BODY_CHARS:
        raise ApiError(f"{path}: the answer is {len(text)} characters, over the limit")
    try:
        json.loads(text, parse_constant=_reject_constant)
    except (ValueError, RecursionError) as error:
        raise ApiError(f"{path}: the answer is not usable JSON: {brief(text)}") from error


@dataclass(frozen=True)
class Files:
    """Where one call's body, its record and a 'nothing there' marker live."""

    body: Path
    meta: Path
    missing: Path

    @classmethod
    def of(cls, root: Path, path: str, params: Mapping[str, Any]) -> Files:
        folder = Path(path.strip("/").replace("/", "__"))
        asked = json.dumps([path, sorted((str(k), str(v)) for k, v in params.items())])
        name = f"{hashlib.sha256(asked.encode()).hexdigest()[:16]}.json"
        return cls(
            root / "raw" / folder / (name + ".gz"),
            root / "meta" / folder / name,
            root / "missing" / folder / name,
        )


class Client:
    """Spends at most ``settings.budget`` requests across runs; ``used`` is what was spent."""

    def __init__(
        self,
        settings: Settings,
        transport: Transport = requests_transport,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.settings = settings
        self.transport = transport
        self.sleep = sleep
        self.ledger = settings.root / "spent.json"
        self.used = self._read_ledger()

    def _read_ledger(self) -> int:
        if not self.ledger.exists():
            return 0
        spent = json.loads(self.ledger.read_text(encoding="utf-8")).get("requests")
        if not isinstance(spent, int) or spent < 0:
            raise ValueError(f"{self.ledger} does not hold a request count")
        return spent

    def saved(self, path: str, params: Mapping[str, Any]) -> Path | None:
        """The body for this call if it was made before, else None."""
        body = Files.of(self.settings.root, path, params).body
        return body if body.exists() else None

    def get(self, path: str, params: Mapping[str, Any], cost: int = 1) -> Path:
        """Make the call (unless it was made before) and return the saved body."""
        _check_call(path, params, cost)
        files = Files.of(self.settings.root, path, params)
        if files.body.exists():
            return files.body
        if files.missing.exists():
            raise KnownMissing(
                f"{path}: nothing there when last asked; delete {files.missing} to ask again"
            )
        response = self._send(path, params, cost)
        if response.status == NOTHING_THERE:
            _write_whole(files.missing, json.dumps(_record(path, params, response.status)))
            raise ApiError(f"{path}: HTTP 404, nothing there: {brief(response.text)}")
        if response.status != 200:
            raise ApiError(f"{path}: HTTP {response.status}: {brief(response.text)}")
        _check_json(path, response.text)
        _write_whole(files.meta, json.dumps(_record(path, params, response.status), indent=1))
        _write_bytes_whole(files.body, gzip.compress(response.text.encode("utf-8"), 6))
        return files.body

    def _send(self, path: str, params: Mapping[str, Any], cost: int) -> Response:
        url = self.settings.base_url + path
        headers = {KEY_HEADER: PLACEHOLDER_KEY, "Accept": "application/json"}
        response = Response(NETWORK_FAILURE, "")
        for attempt in range(self.settings.retries + 1):
            self._charge(cost)
            response = self.transport(url, params, headers, self.settings.timeout)
            if response.status in REFUSED_STATUSES:
                raise Refused(
                    f"{path}: HTTP {response.status}, the key or plan was refused: "
                    f"{brief(response.text)}"
                )
            if response.status not in RETRY_STATUSES:
                break
            if attempt < self.settings.retries:
                self.sleep(self.settings.backoff * 2**attempt)
        return response

    def _charge(self, cost: int) -> None:
        if self.used + cost > self.settings.budget:
            raise BudgetExceeded(
                f"{self.used} requests used; {cost} more would pass the budget of "
                f"{self.settings.budget}"
            )
        self.used += cost
        _write_whole(self.ledger, json.dumps({"requests": self.used}))


def _check_call(path: str, params: Mapping[str, Any], cost: int) -> None:
    if not path.startswith(API_PREFIX):
        raise ValueError(f"path must start with {API_PREFIX}, got {path!r}")
    if isinstance(cost, bool) or not isinstance(cost, int) or cost < 1:
        raise ValueError(f"a call costs at least 1 request, got {cost!r}")
    secret = [str(k) for k in params if SECRET_PARAM.search(str(k))]
    if secret:
        raise ValueError(f"credentials never go in parameters: {secret}")


def _record(path: str, params: Mapping[str, Any], status: int) -> dict[str, Any]:
    return {
        "path": path,
        "params": {str(k): str(v) for k, v in params.items()},
        "status": status,
        "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }
