"""Cross-platform fixture conformance for the Python engine.

Every case in shared/fixtures was produced by the independent naive reference
(scripts/reference_impl.py). The vectorised engine must reproduce it exactly
for discrete models and within 1e-6 for continuous models.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from uca_engine import Simulation
from uca_engine.core.spec import load_library

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "shared" / "fixtures"
LIB = load_library()

MANIFEST = json.loads((FIXTURES / "manifest.json").read_text())["cases"]


def _load(case: dict) -> dict:
    return json.loads((FIXTURES / case["path"]).read_text())


@pytest.mark.parametrize(
    "case", MANIFEST, ids=[f"{c['model']}::{c['case']}" for c in MANIFEST]
)
def test_fixture_matches_reference(case):
    fx = _load(case)
    model = dict(LIB[fx["model"]])
    model["boundary"] = fx["boundary"]
    model["update"] = fx["update"]
    sim = Simulation(model, shape=tuple(fx["shape"]), seed=fx["seed"], initialize=False)
    sim.grid = np.asarray(fx["initial"], dtype=sim.dtype).reshape(sim.shape)
    sim.generation = 0

    continuous = fx["dtype"] == "float32"
    for gen, expected in enumerate(fx["frames"]):
        sim.step()
        actual = sim.grid.reshape(-1)
        exp = np.asarray(expected, dtype=np.float64)
        if continuous:
            err = float(np.max(np.abs(actual.astype(np.float64) - exp)))
            assert err <= 1e-6, (
                f"{case['model']}/{case['case']} gen {gen + 1}: max|delta|={err:g}"
            )
        else:
            mismatch = np.nonzero(actual.astype(np.int64) != exp.astype(np.int64))[0]
            assert mismatch.size == 0, (
                f"{case['model']}/{case['case']} gen {gen + 1}: {mismatch.size} cells differ, "
                f"first at index {mismatch[:5].tolist()}"
            )


def test_manifest_is_not_empty():
    assert len(MANIFEST) >= 25


def test_all_models_have_a_fixture():
    """Every model in the shared library must be covered by at least one fixture."""
    covered = {c["model"] for c in MANIFEST}
    missing = sorted(set(LIB) - covered)
    assert not missing, f"models without fixtures: {missing}"


def test_continuous_fixture_models_keep_float32_dtype():
    from uca_engine.core.spec import validate_model

    continuous = [m for m in LIB.values() if m["rule"]["type"] == "continuous"]
    assert continuous
    for model in continuous:
        normalised = validate_model(model)
        assert normalised["dtype"] == "float32"
        assert normalised["update"] == "synchronous"
        sim = Simulation(model, shape=tuple(normalised["defaultSize"].values()))
        assert sim.dtype is np.float32
