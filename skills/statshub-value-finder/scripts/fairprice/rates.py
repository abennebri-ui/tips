"""Shared arithmetic: recency weights and shrinkage toward a prior."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import NDArray


def recency_weights(count: int, half_life: float) -> NDArray[np.float64]:
    """Weights for matches ordered newest first; a match half_life back counts half."""
    if count < 0:
        raise ValueError(f"count must be zero or more, got {count}")
    if not math.isfinite(half_life) or half_life <= 0:
        raise ValueError(f"half_life must be positive, got {half_life!r}")
    return np.asarray(0.5 ** (np.arange(count) / half_life), dtype=np.float64)


def shrink_ratio(ratio: float, sample: float, shrink_k: float) -> float:
    """Pull a ratio toward 1: at sample == shrink_k it keeps half its distance."""
    _check_sample(sample, shrink_k)
    if sample == 0:
        return 1.0
    return 1.0 + (sample / (sample + shrink_k)) * (ratio - 1.0)


def shrink_rate(own_rate: float, exposure: float, prior_rate: float, shrink_k: float) -> float:
    """Blend a player's own rate with a prior; exposure and shrink_k share a unit."""
    _check_sample(exposure, shrink_k)
    if own_rate < 0 or prior_rate < 0:
        raise ValueError("rates must not be negative")
    if exposure + shrink_k == 0:
        return prior_rate
    return (exposure * own_rate + shrink_k * prior_rate) / (exposure + shrink_k)


def _check_sample(sample: float, shrink_k: float) -> None:
    if not math.isfinite(sample) or sample < 0:
        raise ValueError(f"sample must be zero or more, got {sample!r}")
    if not math.isfinite(shrink_k) or shrink_k < 0:
        raise ValueError(f"shrink constant must be zero or more, got {shrink_k!r}")
