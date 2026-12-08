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
