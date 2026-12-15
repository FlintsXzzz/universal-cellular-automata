"""Initialisation parity with the shared fixtures produced by the reference."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from uca_engine import Simulation
from uca_engine.core.spec import load_library

ROOT = Path(__file__).resolve().parents[2]
CASES = json.loads((ROOT / "shared" / "fixtures" / "initialization.json").read_text())
LIB = load_library()


@pytest.mark.parametrize(
    "case", CASES, ids=[f"{c['model']}::{c['init']['type']}" for c in CASES]
)
def test_initialization_matches_reference(case):
    model = dict(LIB[case["model"]])
    sim = Simulation(
        model, shape=tuple(case["shape"]), seed=case["seed"], initialize=False
    )
    sim.initialize(case["init"])
    if model.get("dtype") == "float32":
        np.testing.assert_allclose(
            sim.grid.reshape(-1).astype(np.float64),
            np.asarray(case["data"], dtype=np.float64),
            rtol=0,
            atol=1e-6,
        )
    else:
        assert sim.grid.reshape(-1).tolist() == case["data"]


def test_random_density_is_approximately_respected():
    sim = Simulation("game_of_life", shape=(100, 100), seed=1, initialize=False)
    sim.initialize({"type": "random", "density": 0.3})
    assert abs(sim.grid.mean() - 0.3) < 0.02


def test_uniform_fills_every_cell():
    sim = Simulation("cyclic", shape=(4, 4), initialize=False)
    sim.initialize({"type": "uniform", "value": 3})
    assert (sim.grid == 3).all()


def test_from_array_requires_matching_length():
    from uca_engine.core.grid import SpecError

    sim = Simulation("game_of_life", shape=(4, 4), initialize=False)
    with pytest.raises(SpecError):
        sim.initialize({"type": "from_array", "data": [1, 0, 1]})


def test_pattern_initialization_places_cells():
    sim = Simulation("game_of_life", shape=(10, 10), initialize=False)
    sim.initialize({"type": "pattern", "name": "glider", "x": 2, "y": 2})
    assert int(sim.grid.sum()) == 5
    assert sim.grid[2, 3] == 1  # glider's top-left cell offset


@pytest.mark.parametrize("name", ["../../etc/passwd", "/etc/passwd"])
def test_pattern_name_cannot_escape_patterns_dir(name):
    from uca_engine.core.grid import SpecError

    sim = Simulation("game_of_life", shape=(4, 4), initialize=False)
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "pattern", "name": name})
    assert ei.value.code == "bad_init"
    assert ei.value.path == "initialization.name"


@pytest.mark.parametrize("name", ["..\\..\\etc\\passwd", "%2e%2e/%2e%2e/etc/passwd"])
def test_pattern_name_with_non_separator_traversal_is_literal(name):
    # On POSIX, backslash and percent-encoding are ordinary filename
    # characters: the name stays inside the patterns directory and resolves
    # to no file (unknown pattern) rather than escaping.
    from uca_engine.core.grid import SpecError

    sim = Simulation("game_of_life", shape=(4, 4), initialize=False)
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "pattern", "name": name})
    assert ei.value.code == "bad_init"
    assert "unknown pattern" in ei.value.message


def test_pattern_name_cannot_escape_through_a_symlink(tmp_path, monkeypatch):
    # resolve() follows symlinks, so containment must be checked on the
    # resolved target, not just on the literal path components.
    import uca_engine.core.simulation as sim_mod
    from uca_engine.core.grid import SpecError

    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "evil.json").write_text("{}")
    patterns = tmp_path / "patterns"
    patterns.mkdir()
    (patterns / "link").symlink_to(outside)
    monkeypatch.setattr(sim_mod, "_PATTERNS_DIR", patterns)

    sim = Simulation("game_of_life", shape=(4, 4), initialize=False)
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "pattern", "name": "link/evil"})
    assert ei.value.code == "bad_init"
    assert "escapes" in ei.value.message


def test_empty_initialization_fills_background():
    from uca_engine.core.spec import load_library

    model = dict(load_library()["game_of_life"])
    model["background"] = 1
    sim = Simulation(model, shape=(4, 4), seed=0, initialize=False)
    sim.initialize({"type": "empty"})
    assert np.all(sim.grid == 1)


def test_from_array_rejects_states_out_of_range_or_non_integral():
    from uca_engine.core.grid import SpecError

    sim = Simulation("game_of_life", shape=(2, 2), initialize=False)
    for data in ([0, 1, 2, 0], [0.5, 1, 0, 0], [0, -1, 0, 0]):
        with pytest.raises(SpecError) as ei:
            sim.initialize({"type": "from_array", "data": data})
        assert ei.value.code == "bad_state"
        assert ei.value.path == "initialization.data"


def test_from_dict_rejects_bad_states_and_generation():
    from uca_engine.core.grid import SpecError

    payload = Simulation("game_of_life", shape=(2, 2), seed=1).to_dict()
    bad = dict(payload, data=[0, 2, 0, 1])
    with pytest.raises(SpecError) as ei:
        Simulation.from_dict(bad)
    assert ei.value.code == "bad_state"
    assert ei.value.path == "data"

    bad = dict(payload, generation="1")
    with pytest.raises(SpecError) as ei:
        Simulation.from_dict(bad)
    assert ei.value.code == "bad_generation"


def test_float32_from_dict_requires_finite_in_range_values():
    from uca_engine.core.grid import SpecError

    payload = Simulation("lenia", shape=(4, 4), seed=1).to_dict()
    payload["data"] = [0.0] * 16
    payload["data"][0] = 1.5  # lenia has 2 states
    with pytest.raises(SpecError) as ei:
        Simulation.from_dict(payload)
    assert ei.value.code == "bad_state"

    payload["data"][0] = float("nan")
    with pytest.raises(SpecError) as ei:
        Simulation.from_dict(payload)
    assert ei.value.code == "bad_state"


def test_centered_and_pattern_dimension_guards():
    from uca_engine.core.grid import SpecError

    model = {
        "id": "gol_3d",
        "name": "gol_3d",
        "dimensions": 3,
        "states": 2,
        "dtype": "int32",
        "neighborhood": {"type": "moore", "radius": 1},
        "boundary": "dead",
        "update": "synchronous",
        "background": 0,
        "rule": {"type": "life", "birth": [3], "survival": [2, 3]},
    }
    sim = Simulation(model, shape=(3, 4, 4), initialize=False)
    with pytest.raises(SpecError) as ei:
        sim.initialize({"type": "centered", "width": 2, "height": 2})
    assert ei.value.path == "initialization"
    with pytest.raises(SpecError):
        sim.initialize({"type": "pattern", "name": "glider"})
    with pytest.raises(SpecError):
        sim.initialize({"type": "noise"})  # float32 only

    # 1D centered remains in contract (the reference supports it).
    m1 = {**model, "dimensions": 1}
    s1 = Simulation(m1, shape=(9,), initialize=False)
    s1.initialize({"type": "centered", "width": 3})
    assert int(s1.grid.sum()) == 3
