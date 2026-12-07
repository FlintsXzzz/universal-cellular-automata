"""Normative semantics tests — these encode docs/SEMANTICS.md directly.

If one of these fails, either the engine or the contract is wrong. Both are
bugs; the contract wins unless it is amended deliberately.
"""

from __future__ import annotations

import numpy as np
import pytest

from uca_engine import Simulation
from uca_engine.core.grid import (
    GridSpec,
    accumulate_counts,
    expand_offsets,
    pad_grid,
)
from uca_engine.core.spec import load_library, validate_model

LIB = load_library()


def model_with(base: str, **overrides):
    m = dict(LIB[base])
    m.update(overrides)
    return m


# ---------------------------------------------------------------- neighbourhoods
def test_moore_radius1_offsets_lexicographic():
    offs = expand_offsets(2, "moore", 1, None)
    assert offs == [
        (-1, -1),
        (-1, 0),
        (-1, 1),
        (0, -1),
        (0, 1),
        (1, -1),
        (1, 0),
        (1, 1),
    ]


def test_von_neumann_radius1_offsets():
    offs = expand_offsets(2, "von_neumann", 1, None)
    assert offs == [(-1, 0), (0, -1), (0, 1), (1, 0)]


def test_custom_offsets_are_sorted():
    offs = expand_offsets(2, "custom", 1, [[1, 0], [-1, 0], [0, 1]])
    assert offs == [(-1, 0), (0, 1), (1, 0)]


def test_zero_offset_is_rejected():
    from uca_engine.core.grid import SpecError

    with pytest.raises(SpecError):
        expand_offsets(2, "custom", 1, [[0, 0]])


def test_moore_radius2_has_24_offsets():
    assert len(expand_offsets(2, "moore", 2, None)) == 24


# ------------------------------------------------------------------- boundaries
def _blinker_at_left_edge(boundary: str):
    m = model_with("game_of_life", boundary=boundary)
    sim = Simulation(m, shape=(5, 5), initialize=False)
    sim.grid[2, 0] = sim.grid[2, 1] = sim.grid[2, 2] = 1
    sim.step()
    return sim.grid


def test_periodic_boundary_wraps_negative_and_overflow():
    g = _blinker_at_left_edge("periodic")
    # Horizontal blinker on a periodic 5x5 torus stays a period-2 oscillator.
    sim = Simulation(
        model_with("game_of_life", boundary="periodic"), shape=(5, 5), initialize=False
    )
    sim.grid[2, 0] = sim.grid[2, 1] = sim.grid[2, 2] = 1
    sim.step()
    after1 = sim.grid.copy()
    sim.step()
    assert np.array_equal(sim.grid, _blinker_initial())
    assert not np.array_equal(after1, _blinker_initial())


def _blinker_initial():
    g = np.zeros((5, 5), dtype=np.int32)
    g[2, 0] = g[2, 1] = g[2, 2] = 1
    return g


def test_dead_boundary_uses_background():
    # A single live cell in a corner dies under `dead` (0 neighbours).
    sim = Simulation(
        model_with("game_of_life", boundary="dead"), shape=(5, 5), initialize=False
    )
    sim.grid[0, 0] = 1
    sim.step()
    assert sim.grid.sum() == 0


def test_reflective_boundary_mirrors():
    # One live cell at the corner of a `reflective` grid sees itself mirrored,
    # so it has 3 neighbours and survives.
    sim = Simulation(
        model_with("game_of_life", boundary="reflective"),
        shape=(5, 5),
        initialize=False,
    )
    sim.grid[0, 0] = 1
    sim.step()
    assert sim.grid[0, 0] == 1


def test_clamp_boundary_repeats_edge():
    sim = Simulation(
        model_with("game_of_life", boundary="clamp"), shape=(5, 5), initialize=False
    )
    sim.grid[0, 0] = 1
    sim.step()
    assert sim.grid[0, 0] == 1


def test_boundaries_differ_on_corner_cell():
    results = {
        b: int(_corner_step(b).sum())
        for b in ("periodic", "dead", "reflective", "clamp")
    }
    assert results["dead"] == 0
    assert results["reflective"] == 1
    assert results["clamp"] == 1


def _corner_step(boundary: str):
    sim = Simulation(
        model_with("game_of_life", boundary=boundary), shape=(5, 5), initialize=False
    )
    sim.grid[0, 0] = 1
    sim.step()
    return sim.grid


# -------------------------------------------------------------------- elementary
def test_rule30_single_seed_first_row():
    sim = Simulation("rule30", shape=(21,), initialize=False)
    sim.grid[10] = 1
    sim.step()
    row = sim.grid.tolist()
    assert row[9:12] == [1, 1, 1]
    assert sum(row) == 3


def test_rule30_matches_bit_table():
    """Exhaustive check of all 8 neighbourhoods against the rule-30 bit table."""
    code = 30
    sim = Simulation("rule30", shape=(40,), initialize=False)
    for triple in range(8):
        left, center, right = (triple >> 2) & 1, (triple >> 1) & 1, triple & 1
        sim.grid[:] = 0
        sim.grid[19:22] = [left, center, right]
        sim.step()
        assert sim.grid[20] == (code >> triple) & 1, f"triple {triple:03b}"


def test_rule90_xor():
    sim = Simulation("rule90", shape=(41,), initialize=False)
    sim.grid[20] = 1
    sim.step()
    assert sim.grid.tolist()[19:22] == [1, 0, 1]


def test_rule184_traffic_jam():
    # Rule 184: a car with an empty cell ahead moves into it, so "1110" -> "1101"
    # (the front car advances; the two behind stay blocked).
    m = model_with("rule184", boundary="dead")
    sim = Simulation(m, shape=(10,), initialize=False)
    sim.grid[3:7] = [1, 1, 1, 0]
    sim.step()
    assert sim.grid.tolist()[3:7] == [1, 1, 0, 1]


# ------------------------------------------------------------------ generations
def test_brians_brain_decay_cycle():
    sim = Simulation("brians_brain", shape=(5, 5), initialize=False)
    sim.grid[2, 2] = 1
    sim.step()
    assert sim.grid[2, 2] == 2, "firing cell must enter refractory state"
    sim.step()
    assert sim.grid[2, 2] == 0, "refractory cell must die"


def test_generations_dying_state_is_last():
    m = model_with("brians_brain", boundary="dead")
    sim = Simulation(m, shape=(3, 3), initialize=False)
    sim.grid[1, 1] = 1
    sim.step()
    assert sim.grid[1, 1] == m["states"] - 1


# --------------------------------------------------------------------- majority
def test_majority_tie_holds_current_state():
    m = model_with("majority", boundary="dead")
    sim = Simulation(m, shape=(3, 3), initialize=False)
    # 2 neighbours of state 1, 2 of state 2, centre state 1 -> strict majority
    # does not exist, so the cell keeps its own state.
    sim.grid[0, 1] = sim.grid[1, 0] = 1
    sim.grid[1, 2] = sim.grid[2, 1] = 2
    sim.grid[1, 1] = 1
    sim.step()
    assert sim.grid[1, 1] == 1


# ------------------------------------------------------------------ statistics
def test_entropy_uniform_is_zero():
    sim = Simulation("game_of_life", shape=(8, 8), initialize=False)
    sim.grid[:] = 1
    st = sim.statistics()
    assert st["population"] == 64
    assert st["entropy"] == pytest.approx(0.0)


def test_entropy_half_and_half_is_one_bit():
    sim = Simulation("game_of_life", shape=(8, 8), initialize=False)
    sim.grid[:4, :] = 1
    st = sim.statistics()
    assert st["population"] == 32
    assert st["entropy"] == pytest.approx(1.0)
    assert st["density"] == pytest.approx(0.5)


def test_state_counts_sum_to_cells():
    sim = Simulation("cyclic", shape=(6, 6), seed=3)
    st = sim.statistics()
    assert sum(st["stateCounts"]) == 36


# --------------------------------------------------------------------- updates
def test_sequential_differs_from_synchronous():
    """Immediate visibility must produce a different result than double buffering."""
    base = model_with("game_of_life", boundary="periodic")
    sync = Simulation(dict(base, update="synchronous"), shape=(16, 16), seed=7)
    seq = Simulation(dict(base, update="sequential"), shape=(16, 16), seed=7)
    assert np.array_equal(sync.grid, seq.grid)
    sync.step()
    seq.step()
    assert not np.array_equal(sync.grid, seq.grid)


def test_random_update_is_seeded_and_reproducible():
    m = model_with("game_of_life", boundary="periodic", update="random")
    a = Simulation(m, shape=(16, 16), seed=11)
    b = Simulation(m, shape=(16, 16), seed=11)
    a.step(3)
    b.step(3)
    assert np.array_equal(a.grid, b.grid)


def test_random_update_differs_with_other_seed():
    m = model_with("game_of_life", boundary="periodic", update="random")
    a = Simulation(m, shape=(16, 16), seed=11)
    b = Simulation(m, shape=(16, 16), seed=12)
    a.step(3)
    b.step(3)
    assert not np.array_equal(a.grid, b.grid)


# --------------------------------------------------------------------- history
def test_step_back_restores_previous_generation():
    sim = Simulation("game_of_life", shape=(16, 16), seed=5)
    before = sim.grid.copy()
    sim.step()
    sim.step_back()
    assert np.array_equal(sim.grid, before)
    assert sim.generation == 0


def test_step_back_without_history_raises():
    from uca_engine.core.grid import SpecError

    sim = Simulation("game_of_life", shape=(8, 8), initialize=False)
    with pytest.raises(SpecError):
        sim.step_back()


# ------------------------------------------------------------ accumulation dtype
def test_accumulate_counts_preserves_float_values():
    """The first view must not be cast through int32 (0.7 * 8 == 5.6)."""
    from uca_engine.core.grid import SpecError

    spec = GridSpec(
        shape=(3, 3),
        boundary="dead",
        background=0,
        offsets=tuple(expand_offsets(2, "moore", 1)),
    )
    grid = np.full((3, 3), 0.7, dtype=np.float32)
    padded = pad_grid(grid, spec)
    acc = accumulate_counts(padded, spec)
    assert acc.dtype == np.result_type(np.float32, np.int32)
    assert float(acc[1, 1]) == pytest.approx(5.6)
    assert float(acc[0, 0]) == pytest.approx(2.1)  # corner has 3 neighbours

    ints = accumulate_counts(pad_grid(grid.astype(np.int32), spec), spec)
    assert ints.dtype == np.int32
    assert int(ints[1, 1]) == 0  # truncation would give the same, but dtype matters

    spec_float_bg = GridSpec(
        shape=(2, 2),
        boundary="dead",
        background=0.5,
        offsets=((-1, 0),),
    )
    with pytest.raises(SpecError) as ei:
        pad_grid(np.zeros((2, 2), dtype=np.int32), spec_float_bg)
    assert ei.value.code == "bad_background"


# ------------------------------------------------------------------- totalistic
def _totalistic_model(table, **overrides):
    m = dict(LIB["totalistic_demo"])
    m["rule"] = dict(m["rule"], table=table, **overrides)
    return m


def test_totalistic_table_length_is_checked_at_validation_and_construction():
    from uca_engine.core.grid import SpecError
    from uca_engine.rules import TotalisticRule

    valid = list(LIB["totalistic_demo"]["rule"]["table"])
    assert len(valid) == 17  # 8 offsets * (3 states - 1) + 1
    for bad in (valid[:-1], valid + [0]):
        with pytest.raises(SpecError) as ei:
            validate_model(_totalistic_model(bad))
        assert ei.value.code == "bad_rule"
        with pytest.raises(SpecError):
            TotalisticRule({"table": bad}, 3)
    validate_model(_totalistic_model(valid))


def _cellwise_from_snapshot(sim):
    """Evaluate cell_value for every cell against one shared padded snapshot."""
    from uca_engine.core.grid import shifted_slices

    grid = sim.grid
    padded = pad_grid(grid, sim.spec)
    pads = sim.spec.pad_width()
    out = np.zeros(sim.shape, dtype=sim.dtype)
    for coord in np.ndindex(*sim.shape):
        nbrs = [
            int(shifted_slices(padded, off, pads, sim.shape)[coord])
            for off in sim.spec.offsets
        ]
        out[coord] = sim.rule.cell_value(
            int(grid[coord]),
            nbrs,
            {"generation": sim.generation, "rng": sim.rng},
        )
    return out


def test_totalistic_sync_and_cell_paths_share_one_table():
    from uca_engine.rules import build_rule

    m = _totalistic_model(list(LIB["totalistic_demo"]["rule"]["table"]))
    sim = Simulation(m, shape=(5, 5), seed=3, initialize=False)
    sim.initialize({"type": "random_states"})
    rule = build_rule(validate_model(m)["rule"], 3, offsets=sim.spec.offsets)
    assert isinstance(rule.table, np.ndarray)
    assert np.array_equal(sim._step_sync(), _cellwise_from_snapshot(sim))


def test_totalistic_include_center_extends_expected_length():
    table = [0] * (8 * 2 + 1 + 2)
    model = _totalistic_model(table, include_center=True)
    validate_model(model)
    sim = Simulation(model, shape=(4, 4), seed=2, initialize=False)
    sim.initialize({"type": "random_states"})
    assert np.array_equal(sim._step_sync(), _cellwise_from_snapshot(sim))
