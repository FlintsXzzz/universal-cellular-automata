"""Periodicity, still-life detection and statistics series."""

from __future__ import annotations

from typing import Sequence

import numpy as np

from ..core import Simulation
from ..core.spec import load_library

__all__ = ["detect_period", "is_still_life", "population_series", "entropy_series"]


def detect_period(grids: Sequence[np.ndarray], max_period: int = 64) -> int | None:
    """Smallest period ``p`` such that the grid sequence repeats within ``max_period``.

    Two grids ``grids[i + p]`` and ``grids[i]`` must be exactly equal for the
    whole trailing window. Returns ``None`` when no period repeats.
    """
    seq = [np.asarray(g) for g in grids]
    n = len(seq)
    if n < 2:
        return None
    limit = min(int(max_period), n - 1)
    for p in range(1, limit + 1):
        ok = True
        for i in range(0, n - p):
            if not np.array_equal(seq[i + p], seq[i]):
                ok = False
                break
        if ok:
            return p
    return None


def is_still_life(grid: np.ndarray, model: dict | None = None) -> bool:
    """Return True when one step leaves ``grid`` unchanged."""
    m = dict(model or load_library()["game_of_life"])
    arr = np.asarray(grid)
    sim = Simulation(m, shape=tuple(int(s) for s in arr.shape), initialize=False)
    sim.grid = arr.astype(sim.dtype).reshape(sim.shape).copy()
    before = sim.grid.copy()
    sim.step()
    return bool(np.array_equal(sim.grid, before))


def population_series(grids: Sequence[np.ndarray]) -> list[int]:
    """Per-grid population (count of non-zero cells) in row-major order."""
    out: list[int] = []
    for g in grids:
        arr = np.asarray(g)
        if np.issubdtype(arr.dtype, np.floating):
            out.append(int(np.count_nonzero(arr > 0.5)))
        else:
            out.append(int(np.count_nonzero(arr)))
    return out


def entropy_series(grids: Sequence[np.ndarray], states: int) -> list[float]:
    """Shannon entropy in bits per grid over the state histogram."""
    out: list[float] = []
    for g in grids:
        arr = np.asarray(g).reshape(-1)
        total = int(arr.size)
        counts = [int(np.count_nonzero(arr == s)) for s in range(int(states))]
        ent = 0.0
        for c in counts:
            if c:
                p = c / total if total else 0.0
                ent -= p * float(np.log2(p))
        out.append(float(ent))
    return out
