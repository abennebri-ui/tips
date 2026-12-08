"""The worked example printed in SKILL.md must run through the command as written."""

import re
from pathlib import Path

import pytest

from fairprice import cli

SKILL = Path(__file__).parents[2] / "skills" / "statshub-value-finder" / "SKILL.md"


@pytest.mark.integration
def test_example_in_the_skill_text_is_priced() -> None:
    blocks = re.findall(r"```json\n(.*?)```", SKILL.read_text(encoding="utf-8"), flags=re.DOTALL)
    assert len(blocks) == 1

    reply, status = cli.run(blocks[0])

    assert status == 0, reply["error"]
    striker = reply["data"]["players"][0]["stats"]
    assert set(striker) == {"shots", "fouls", "card"}
    assert striker["shots"]["by_bookmaker"]["Bet365"]["rule_source"] == "stated on the market"
