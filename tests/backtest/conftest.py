"""A small made-up league for the backtest tests: four teams, two seasons."""

from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
import pytest

TEAMS = (3, 7, 8, 14)
OUTFIELD = (("D", "4-3-3"),) * 4 + (("M", "4-3-3"),) * 3 + (("F", "4-3-3"),) * 3


def _results() -> pd.DataFrame:
    rng = np.random.default_rng(5)
    rows = []
    for season, start in ((2026, "2025-08-10"), (2027, "2026-08-10")):
        fixtures = list(itertools.permutations(TEAMS, 2)) * 3
        dates = pd.date_range(start, periods=len(fixtures), freq="7D")
        for date, (home, away) in zip(dates, fixtures, strict=True):
            row = {
                "season": season,
                "date": date,
                "home_code": home,
                "away_code": away,
                "referee": "A Referee" if home % 2 else "B Referee",
                "odds_home": 2.1,
                "odds_draw": 3.4,
                "odds_away": 3.6,
                "odds_over25": 1.9,
                "odds_under25": 1.95,
                "match_id": f"{season}-{home}-{away}-{date.date()}",
            }
            for side in ("home", "away"):
                row[f"{side}_shots"] = float(rng.poisson(13))
                row[f"{side}_sot"] = float(rng.poisson(4))
                row[f"{side}_corners"] = float(rng.poisson(5))
                row[f"{side}_fouls"] = float(rng.poisson(11))
                row[f"{side}_yellows"] = float(rng.poisson(2))
                row[f"{side}_reds"] = 0.0
            rows.append(row)
    return pd.DataFrame(rows)


def _players(results: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(6)
    rows = []
    for match in results.itertuples(index=False):
        for side, code in (("home", match.home_code), ("away", match.away_code)):
            for slot, (coarse, formation) in enumerate(OUTFIELD, start=1):
                went_off = slot == 10
                rows.append(
                    _player_row(
                        match,
                        side,
                        code * 100 + slot,
                        coarse,
                        formation,
                        slot,
                        rng,
                        60.0 if went_off else 90.0,
                        True,
                    )
                )
            rows.append(
                _player_row(match, side, code * 100 + 11, "F", None, None, rng, 30.0, False)
            )
    return pd.DataFrame(rows)


def _player_row(match, side, player, coarse, formation, slot, rng, minutes, started) -> dict:
    return {
        "season": match.season,
        "match_id": match.match_id,
        "date": match.date,
        "gw": 1,
        "player": player,
        "name": f"P{player}",
        "coarse": coarse,
        "side": side,
        "started": started,
        "minutes": minutes,
        "shots": float(rng.poisson(1.2)),
        "sot": float(rng.poisson(0.4)),
        "tackles": float(rng.poisson(1.5)) if match.season == 2026 else np.nan,
        "fouls": float(rng.poisson(1.0)),
        "fouls_won": float(rng.poisson(1.0)),
        "carded": float(rng.uniform() < 0.1),
        "start_min": 0.0 if started else 60.0,
        "finish_min": minutes if started else 90.0,
        "formation": formation,
        "slot": slot,
    }


@pytest.fixture(scope="session")
def league_results() -> pd.DataFrame:
    return _results()


@pytest.fixture(scope="session")
def league_players(league_results: pd.DataFrame) -> pd.DataFrame:
    return _players(league_results)
