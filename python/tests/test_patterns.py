"""Pattern library correctness — each pattern is exercised through the engine.

Patterns are only "correct" if they exhibit the documented behaviour under
Conway's rules, so every assertion here is a behavioural one.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from uca_engine import Simulation
from uca_engine.core.spec import load_library

ROOT = Path(__file__).resolve().parents[2]
PATTERNS = ROOT / "shared" / "patterns"
_LIB = load_library()


def place(sim: Simulation, name: str, ox: int, oy: int, value: int = 1) -> None:
    cells = json.loads((PATTERNS / f"{name}.json").read_text())["cells"]
    for cx, cy in cells:
        sim.grid[oy + cy, ox + cx] = value


def gol(shape=(30, 30), boundary="dead") -> Simulation:
    m = dict(json.loads(json.dumps(_LIB["game_of_life"])))
    m["boundary"] = boundary
    return Simulation(m, shape=shape, initialize=False)


def test_block_is_a_still_life():
    sim = gol()
    place(sim, "block", 10, 10)
    before = sim.grid.copy()
    sim.step(4)
    assert np.array_equal(sim.grid, before)
    assert int(sim.grid.sum()) == 4


def test_blinker_period_two():
    sim = gol()
    place(sim, "blinker", 10, 10)
    a = sim.grid.copy()
    sim.step()
    b = sim.grid.copy()
    assert not np.array_equal(a, b)
    assert int(b.sum()) == 3
    sim.step()
    assert np.array_equal(sim.grid, a)


def test_toad_period_two():
    sim = gol()
    place(sim, "toad", 10, 10)
    a = sim.grid.copy()
    sim.step()
    assert int(sim.grid.sum()) == 6
    assert not np.array_equal(sim.grid, a)
    sim.step()
    assert np.array_equal(sim.grid, a)


def test_beacon_period_two():
    sim = gol()
    place(sim, "beacon", 10, 10)
    a = sim.grid.copy()
    assert int(a.sum()) == 6, "a beacon is 6 cells"
    sim.step()
    assert int(sim.grid.sum()) == 8, "beacon expands to 8 cells on odd generations"
    sim.step()
    assert np.array_equal(sim.grid, a)


def test_pulsar_period_three():
    sim = gol(shape=(40, 40))
    place(sim, "pulsar", 10, 10)
    a = sim.grid.copy()
    assert int(a.sum()) == 48
    sim.step(3)
    assert np.array_equal(sim.grid, a)
    sim.step(1)
    assert not np.array_equal(sim.grid, a)


def test_glider_translates_one_cell_diagonally_every_four_generations():
    sim = gol()
    place(sim, "glider", 5, 5)
    start = sim.grid.copy()
    sim.step(4)
    assert int(sim.grid.sum()) == 5
    expected = np.zeros_like(start)
    # The glider in shared/patterns/glider.json moves down-right.
    expected[1:, 1:] = start[:-1, :-1]
    assert np.array_equal(sim.grid, expected)


def test_lwss_translates_two_cells_horizontally_every_four_generations():
    sim = gol()
    place(sim, "lwss", 10, 10)
    start = sim.grid.copy()
    sim.step(4)
    assert int(sim.grid.sum()) == 9
    ys, xs = np.nonzero(start)
    ys2, xs2 = np.nonzero(sim.grid)
    assert np.array_equal(ys, ys2), "LWSS must keep its row"
    assert abs(int(xs2.min()) - int(xs.min())) == 2


def test_r_pentomino_evolves_without_dying():
    sim = gol(shape=(60, 60))
    place(sim, "r_pentomino", 25, 25)
    sim.step(100)
    assert int(sim.grid.sum()) > 20, "r-pentomino is a long-lived methuselah"


def test_gosper_glider_gun_emits_gliders():
    sim = gol(shape=(80, 80))
    place(sim, "gosper_glider_gun", 5, 5)
    assert int(sim.grid.sum()) == 36
    sim.step(30)
    pop30 = int(sim.grid.sum())
    sim.step(90)
    pop120 = int(sim.grid.sum())
    assert pop120 > pop30 + 5, f"gun should emit gliders: {pop30} -> {pop120}"
    # The gun body must still be intact after 120 generations.
    assert int(sim.grid[5:14, 5:41].sum()) >= 30


def test_every_pattern_file_has_consistent_metadata():
    for path in sorted(PATTERNS.glob("*.json")):
        d = json.loads(path.read_text())
        cells = d["cells"]
        assert cells, f"{path.name} is empty"
        w = max(x for x, _ in cells) + 1
        h = max(y for _, y in cells) + 1
        assert d["width"] == w, f"{path.name}: width {d['width']} != {w}"
        assert d["height"] == h, f"{path.name}: height {d['height']} != {h}"
        assert len({tuple(c) for c in cells}) == len(cells), (
            f"{path.name}: duplicate cells"
        )
