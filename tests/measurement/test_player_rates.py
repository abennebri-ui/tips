"""The sample label on each measured player stat."""

from __future__ import annotations

import numpy as np
import pandas as pd

from measurement.player_rates import _seasons_label


def test_label_names_scored_seasons_and_earlier_history() -> None:
    # Arrange
    starts = pd.DataFrame({"season": [2018, 2022, 2023, 2026]})
    scored = np.array([False, False, True, True])

    # Act
    label = _seasons_label(starts, scored)

    # Assert
    assert label == "season end years 2023 to 2026 (history from 2018)"


def test_label_is_plain_when_every_season_is_scored() -> None:
    starts = pd.DataFrame({"season": [2025, 2026]})

    label = _seasons_label(starts, np.array([True, True]))

    assert label == "season end years 2025 to 2026"
