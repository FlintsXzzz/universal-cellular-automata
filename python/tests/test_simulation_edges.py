"""Simulation ingress and lifecycle edges: bad shapes/data, init errors, history."""

from __future__ import annotations

import json

import numpy as np
import pytest

from uca_engine import Simulation
from uca_engine.core.grid import SpecError


def _gol(shape=(2, 2)):
    return Simulation("game_of_life", shape=shape, seed=1, initialize=False)


def test_non_integer_shape_axes_raise_bad_shape():
    with pytest.raises(SpecError) as ei:
        Simulation("game_of_life", shape=("x", 4), initialize=False)
    assert ei.value.code == "bad_shape"


def test_from_array_ragged_data_raises_bad_state():
    sim = _gol()
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "from_array", "data": [[1], [1, 2]]})
    assert ei.value.code == "bad_state"


def test_from_array_scalar_data_raises_bad_state():
    sim = _gol()
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "from_array", "data": 3})
    assert ei.value.code == "bad_state"


def test_from_array_non_numeric_data_on_float_model_raises_bad_state():
    sim = Simulation("lenia", shape=(2, 2), seed=1, initialize=False)
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "from_array", "data": ["a", "b", "c", "d"]})
    assert ei.value.code == "bad_state"


def test_from_array_non_numeric_data_on_int_model_raises_bad_state():
    sim = _gol()
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "from_array", "data": ["a", "b", "c", "d"]})
    assert ei.value.code == "bad_state"


def test_from_array_requires_data():
    sim = _gol()
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "from_array"})
    assert ei.value.code == "bad_init"
    assert ei.value.path == "initialization.data"


def test_unknown_initialization_type_raises_bad_init():
    sim = _gol()
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "bogus"})
    assert ei.value.code == "bad_init"
    assert ei.value.path == "initialization.type"


def test_pattern_initialization_is_2d_only():
    sim = Simulation("rule110", shape=(6,), seed=1, initialize=False)
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "pattern", "name": "blinker"})
    assert ei.value.code == "bad_init"


def test_pattern_requires_name():
    sim = _gol()
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "pattern"})
    assert ei.value.code == "bad_init"
    assert ei.value.path == "initialization.name"


def test_pattern_unknown_name_rejected():
    sim = _gol()
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "pattern", "name": "no_such_pattern_xyz"})
    assert ei.value.code == "bad_init"
    assert ei.value.path == "initialization.name"


def test_clear_zeroes_grid_generation_and_history():
    sim = Simulation("game_of_life", shape=(4, 4), seed=1)
    sim.step(2)
    assert sim.can_step_back()
    sim.clear()
    assert sim.generation == 0
    assert int(np.count_nonzero(sim.grid)) == 0
    assert not sim.can_step_back()


def test_history_limit_zero_disables_history():
    sim = Simulation(
        "game_of_life", shape=(4, 4), seed=1, initialize=False, history_limit=0
    )
    sim.step()
    assert not sim.can_step_back()


def test_run_alias_advances_generations():
    sim = _gol()
    sim.run(3)
    assert sim.generation == 3


def test_float32_statistics_counts_nonzero_cells():
    sim = Simulation("lenia", shape=(2, 2), seed=1, initialize=False)
    sim.grid[0, 0] = 0.5
    stats = sim.statistics()
    assert stats["population"] == 1
    assert stats["stateCounts"] == [3, 1]
    assert stats["density"] == 0.25


def test_from_dict_length_mismatch_rejected():
    sim = Simulation("game_of_life", shape=(2, 2), seed=1, initialize=False)
    payload = sim.to_dict()
    payload["data"] = payload["data"][:-1]
    with pytest.raises(SpecError) as ei:
        Simulation.from_dict(payload)
    assert ei.value.code == "bad_state"


def test_from_dict_negative_generation_rejected():
    sim = Simulation("game_of_life", shape=(2, 2), seed=1, initialize=False)
    payload = sim.to_dict()
    payload["generation"] = -1
    with pytest.raises(SpecError) as ei:
        Simulation.from_dict(payload)
    assert ei.value.code == "bad_generation"


def test_save_writes_round_trippable_json(tmp_path):
    sim = Simulation("game_of_life", shape=(2, 2), seed=5, initialize=False)
    path = tmp_path / "state.json"
    sim.save(path)
    payload = json.loads(path.read_text())
    assert payload == sim.to_dict()
    restored = Simulation.from_dict(payload)
    assert np.array_equal(restored.grid, sim.grid)
