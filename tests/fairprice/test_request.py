"""Strict readers for request values: only real numbers, flags, lists and objects."""

import math

import pytest

from fairprice import request as read

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("value", [0, 3, 2.5])
def test_number_accepts_real_numbers(value: float) -> None:
    assert read.number(value, "x") == float(value)


@pytest.mark.parametrize("value", ["12", True, None, math.nan, math.inf, [1], -0.1])
def test_number_refuses_text_flags_and_non_finite(value: object) -> None:
    with pytest.raises(ValueError, match="x must be"):
        read.number(value, "x")


def test_number_enforces_its_bounds() -> None:
    with pytest.raises(ValueError, match="between 0 and 1"):
        read.number(5, "p_start", maximum=1.0)


@pytest.mark.parametrize("value", [2.9, "3", True, -1])
def test_whole_refuses_fractions_and_text(value: object) -> None:
    with pytest.raises(ValueError, match="whole number"):
        read.whole(value, "matches")


def test_whole_accepts_a_float_that_is_whole() -> None:
    assert read.whole(20.0, "matches") == 20


@pytest.mark.parametrize("value", ["false", 1, 0, None])
def test_flag_refuses_anything_but_true_or_false(value: object) -> None:
    with pytest.raises(ValueError, match="true or false"):
        read.flag(value, "started")


def test_mapping_and_rows_name_what_was_wrong() -> None:
    with pytest.raises(ValueError, match="teams.home must be an object"):
        read.mapping([1], "teams.home")
    with pytest.raises(ValueError, match="players must be a list"):
        read.rows("abc", "players")
    with pytest.raises(ValueError, match="players must be a list"):
        read.rows({"a": 1}, "players")


def test_need_refuses_missing_and_null() -> None:
    with pytest.raises(ValueError, match="missing 'teams' in the request"):
        read.need({"teams": None}, "teams", "the request")


@pytest.mark.parametrize("value", [2, 1.0, 0.25, -0.5, "1.5"])
def test_line_must_be_a_half_line(value: object) -> None:
    with pytest.raises(ValueError, match="end in .5"):
        read.half_line(value, "lines")


def test_half_line_accepts_a_half() -> None:
    assert read.half_line(1.5, "lines") == 1.5
