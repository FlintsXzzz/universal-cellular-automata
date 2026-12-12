"""Analysis: periodicity, still-life detection and statistics series."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from uca_engine import Simulation
from uca_engine.analysis import (
    detect_period,
    entropy_series,
    is_still_life,
    population_series,
)
from uca_engine.core.spec import load_library

ROOT = Path(__file__).resolve().parents[2]
PATTERNS = ROOT / "shared" / "patterns"
LIB = load_library()


def _sim(boundary: str = "dead") -> Simulation:
    m = json.loads(json.dumps(LIB["game_of_life"]))
    m["boundary"] = boundary
    return Simulation(m, shape=(40, 40), initialize=False)


def test_blinker_has_period_two():
    sim = _sim()
    sim.grid[10, 10] = 1
    sim.grid[10, 11] = 1
    sim.grid[10, 12] = 1
    grids = [sim.grid.copy()]
    for _ in range(2):
        sim.step()
        grids.append(sim.grid.copy())
    assert detect_period(grids, max_period=8) == 2


def test_block_is_still_life_with_period_one():
    sim = _sim()
    sim.grid[10:12, 10:12] = 1
    sim.step()
    assert is_still_life(sim.grid)
    grids = [sim.grid.copy(), sim.grid.copy(), sim.grid.copy()]
    assert detect_period(grids) == 1


def test_random_sequence_has_no_period():
    sim = Simulation("game_of_life", shape=(16, 16), seed=5, initialize=False)
    sim.randomize(density=0.3)
    grids = [sim.grid.copy()]
    for _ in range(4):
        sim.step()
        grids.append(sim.grid.copy())
    assert detect_period(grids, max_period=8) is None


def test_pulsar_has_period_three():
    sim = Simulation("game_of_life", shape=(40, 40), initialize=False)
    for cx, cy in json.loads((PATTERNS / "pulsar.json").read_text())["cells"]:
        sim.grid[10 + cy, 10 + cx] = 1
    grids = [sim.grid.copy()]
    for _ in range(3):
        sim.step()
        grids.append(sim.grid.copy())
    assert detect_period(grids, max_period=8) == 3


def test_population_series_counts_nonzero_cells():
    sim = Simulation("game_of_life", shape=(8, 8), initialize=False)
    sim.grid[0, 0] = 1
    series = population_series([sim.grid.copy(), sim.grid.copy()])
    assert series == [1, 1]


def test_entropy_series_reflects_state_distribution():
    g = np.zeros((4, 4), dtype=np.int32)
    g[0, :] = 1
    g[1, :] = 2
    series = entropy_series([g, g], states=3)
    assert len(series) == 2
    # p = (0.5, 0.25, 0.25) -> H = -sum(p log2 p) = 1.5 bits
    assert series[0] == pytest.approx(1.5)


def test_detect_period_needs_at_least_two_grids():
    g = np.zeros((4, 4), dtype=np.int32)
    assert detect_period([]) is None
    assert detect_period([g]) is None


def test_population_series_float_grid_uses_half_threshold():
    above = np.array([[0.6, 0.4], [1.0, 0.0]])
    boundary = np.array([[0.5, 0.51]])
    # Strictly greater than 0.5 counts; exactly 0.5 does not.
    assert population_series([above, boundary]) == [2, 1]
