"""Lineup slots map to the seven measured position groups."""

import pytest

from fairprice.positions import GROUPS, position_group

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("slot", "group"),
    [
        ("ST", "ST"),
        ("cf", "ST"),
        ("RST", "ST"),
        ("LW", "W"),
        ("RM", "W"),
        ("CAM", "AM"),
        ("LAM", "AM"),
        ("SS", "AM"),
        ("RCDM", "CM"),
        ("LCM", "CM"),
        ("CDM", "CM"),
        ("CM", "CM"),
        ("LB", "FB"),
        ("RWB", "FB"),
        ("RCB", "CB"),
        ("CB", "CB"),
        (" gk ", "GK"),
    ],
)
def test_slot_maps_to_group(slot: str, group: str) -> None:
    assert position_group(slot) == group


@pytest.mark.parametrize("group", GROUPS)
def test_group_names_pass_through(group: str) -> None:
    assert position_group(group) == group


@pytest.mark.parametrize("coarse", ["F", "M", "D"])
def test_profile_positions_are_refused(coarse: str) -> None:
    with pytest.raises(ValueError, match="too coarse"):
        position_group(coarse)


def test_unknown_code_is_refused() -> None:
    with pytest.raises(ValueError, match="unknown position"):
        position_group("LIBERO")
