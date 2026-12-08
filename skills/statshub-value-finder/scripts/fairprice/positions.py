"""Map a lineup slot (as StatsHub's getLineups names it) to the position group measured.

The constants are measured for seven groups: ST, W, AM, CM, FB, CB, GK. Profile
positions (F, M, D) are too coarse to price from and are refused.
"""

from __future__ import annotations

GROUPS = ("ST", "W", "AM", "CM", "FB", "CB", "GK")
_EXACT = {
    "GK": "GK",
    "SW": "CB",
    "LB": "FB",
    "RB": "FB",
    "WB": "FB",
    "LWB": "FB",
    "RWB": "FB",
    "LW": "W",
    "RW": "W",
    "LM": "W",
    "RM": "W",
    "LWF": "W",
    "RWF": "W",
    "SS": "AM",
    "ST": "ST",
    "CF": "ST",
    "FW": "ST",
    "LS": "ST",
    "RS": "ST",
    "LST": "ST",
    "RST": "ST",
    "LF": "ST",
    "RF": "ST",
    "LCF": "ST",
    "RCF": "ST",
}
_COARSE = ("F", "M", "D", "G")


def position_group(code: str) -> str:
    """The measured group for a slot code such as RCDM, LCB or CAM."""
    slot = str(code).strip().upper()
    if slot in GROUPS:
        return slot
    if slot in _EXACT:
        return _EXACT[slot]
    if slot.endswith("CB"):
        return "CB"
    if slot.endswith("AM"):
        return "AM"
    if slot.endswith(("DM", "CM")):
        return "CM"
    if slot in _COARSE:
        raise ValueError(
            f"position {code!r} is too coarse; use his slot from the lineup (e.g. RCDM, LW, ST)"
        )
    raise ValueError(f"unknown position {code!r}; expected a lineup slot or one of {GROUPS}")
