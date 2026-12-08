"""The command line wrapper: JSON in, one JSON envelope out."""

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from fairprice import cli

FIXTURE = Path(__file__).parent / "fixtures" / "example_batch.json"
SCRIPTS = Path(__file__).parents[2] / "skills" / "statshub-value-finder" / "scripts"


@pytest.mark.unit
def test_valid_request_returns_prices_and_status_zero() -> None:
    reply, status = cli.run(FIXTURE.read_text(encoding="utf-8"))

    assert status == 0
    assert reply["ok"] is True and reply["error"] is None
    assert reply["data"]["constants_version"]
    assert len(reply["data"]["players"]) == 3


@pytest.mark.unit
@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("not json", "not valid JSON"),
        ("[1, 2]", "must be a JSON object"),
        ('{"competition": "premier_league"}', "teams"),
    ],
)
def test_bad_input_returns_an_error_envelope(text: str, message: str) -> None:
    reply, status = cli.run(text)

    assert status == 1
    assert reply["ok"] is False and reply["data"] is None
    assert message in reply["error"]


@pytest.mark.unit
def test_main_writes_one_json_object() -> None:
    out = io.StringIO()

    status = cli.main([], io.StringIO(FIXTURE.read_text(encoding="utf-8")), out)

    assert status == 0
    assert json.loads(out.getvalue())["ok"] is True
    assert out.getvalue().count("\n") == 1


@pytest.mark.unit
def test_pretty_flag_indents_the_reply() -> None:
    out = io.StringIO()

    cli.main(["--pretty"], io.StringIO("{}"), out)

    assert out.getvalue().count("\n") > 1


@pytest.mark.integration
def test_runs_as_a_module_from_the_skill_folder() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "fairprice.cli"],
        input=FIXTURE.read_text(encoding="utf-8"),
        capture_output=True,
        text=True,
        cwd=SCRIPTS,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["ok"] is True


@pytest.mark.unit
@pytest.mark.parametrize(
    "edit",
    [
        lambda r: r["teams"]["home"].update(history=None),
        lambda r: r.update(players=["x"]),
        lambda r: r["players"][0].update(starts=float("inf")),
        lambda r: r.update(bookmakers=[1]),
        lambda r: r["teams"]["home"]["league_avg"].update(shots=1e12),
    ],
)
def test_no_malformed_request_escapes_as_an_exception(edit) -> None:
    request = json.loads(FIXTURE.read_text(encoding="utf-8"))
    edit(request)

    reply, status = cli.run(json.dumps(request))

    assert status == 1
    assert reply["ok"] is False and reply["error"]


@pytest.mark.unit
def test_a_broken_constants_file_is_named_as_such(tmp_path, monkeypatch) -> None:
    broken = tmp_path / "constants.json"
    broken.write_text("{not json", encoding="utf-8")
    monkeypatch.setattr(cli, "load", lambda: cli.constants_module.load(broken))

    reply, status = cli.run(FIXTURE.read_text(encoding="utf-8"))

    assert status == 1
    assert "constants file" in reply["error"]
