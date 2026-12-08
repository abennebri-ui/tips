"""Count distributions: turn a mean and a dispersion into every line's chance.

Dispersion is variance divided by mean. Below 1 a binomial is used, near 1 a
Poisson, above 1 a negative binomial. One distribution prices a whole ladder.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

import numpy as np
from numpy.typing import NDArray
from scipy.stats import binom, nbinom, poisson

Pmf = NDArray[np.float64]

POISSON_BAND_LOW = 0.98
POISSON_BAND_HIGH = 1.02
TAIL_MASS = 1e-10
MIN_SUPPORT = 12
MAX_MEAN = 200.0  # far above any football count; stops a mistyped input filling memory


def _support_size(mean: float, dispersion: float) -> int:
    spread = math.sqrt(max(mean * max(dispersion, 1.0), 1e-12))
    return max(MIN_SUPPORT, int(math.ceil(mean + 12.0 * spread + 10.0)))


def pmf(mean: float, dispersion: float) -> Pmf:
    """Probability of each count 0, 1, 2, ... for the given mean and dispersion."""
    if not math.isfinite(mean) or mean < 0:
        raise ValueError(f"mean must be a finite number of zero or more, got {mean!r}")
    if mean > MAX_MEAN:
        raise ValueError(f"mean {mean!r} is above {MAX_MEAN:g}; check the inputs")
    if not math.isfinite(dispersion) or dispersion <= 0:
        raise ValueError(f"dispersion must be a positive number, got {dispersion!r}")
    values = np.arange(_support_size(mean, dispersion))
    if mean == 0:
        out = np.zeros(len(values))
        out[0] = 1.0
        return out
    if dispersion < POISSON_BAND_LOW:
        trials = max(1, int(math.ceil(mean / (1.0 - dispersion))))
        raw = binom.pmf(values, trials, mean / trials)
    elif dispersion <= POISSON_BAND_HIGH:
        raw = poisson.pmf(values, mean)
    else:
        size = mean / (dispersion - 1.0)
        raw = nbinom.pmf(values, size, size / (size + mean))
    return _normalise(np.asarray(raw, dtype=np.float64))


def _normalise(raw: Pmf) -> Pmf:
    total = float(raw.sum())
    if total <= 0:
        raise ValueError("distribution has no probability mass")
    return raw / total


def p_over(dist: Pmf, line: float) -> float:
    """Chance the count is strictly above the line (over 1.5 means two or more)."""
    if not math.isfinite(line) or line < 0:
        raise ValueError(f"line must be zero or more, got {line!r}")
    first_winning = int(math.floor(line)) + 1
    if first_winning >= len(dist):
        return 0.0
    return float(min(1.0, max(0.0, dist[first_winning:].sum())))


def ladder(dist: Pmf, lines: Iterable[float]) -> dict[float, float]:
    """Chance of going over each line, all from the same distribution."""
    return {float(line): p_over(dist, line) for line in lines}


def convolve(first: Pmf, second: Pmf) -> Pmf:
    """Distribution of the sum of two independent counts."""
    return _normalise(np.convolve(first, second))


def mix(parts: Sequence[tuple[float, Pmf]]) -> Pmf:
    """Weighted mixture of distributions; weights must sum to one."""
    if not parts:
        raise ValueError("mix needs at least one distribution")
    total_weight = sum(weight for weight, _ in parts)
    if abs(total_weight - 1.0) > 1e-6:
        raise ValueError(f"mixture weights must sum to 1, got {total_weight:.6f}")
    if any(weight < 0 for weight, _ in parts):
        raise ValueError("mixture weights must not be negative")
    length = max(len(dist) for _, dist in parts)
    out = np.zeros(length)
    for weight, dist in parts:
        out[: len(dist)] += weight * dist
    return _normalise(out)


def fair_odds(chance: float) -> float:
    """Decimal odds with no margin for a given chance."""
    if not 0.0 <= chance <= 1.0:
        raise ValueError(f"chance must be between 0 and 1, got {chance!r}")
    return math.inf if chance == 0 else 1.0 / chance
