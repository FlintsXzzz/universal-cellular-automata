"""Draw-consumption conformance.

Sequence parity is not enough: if the two engines consume a different *number*
of draws for the same operation, they agree at generation 0 and diverge at
generation 1. This suite pins the count, using expectations derived from the
reference PRNG rather than from the engine under test.

See `shared/fixtures/rng_consumption.json` and the hand-written test at the end
that asserts the semantic intent directly.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from uca_engine.core import Simulation

FIXTURE = (
    Path(__file__).resolve().parents[2] / "shared" / "fixtures" / "rng_consumption.json"
)
CASES = json.loads(FIXTURE.read_text())["cases"]


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_draw_consumption_matches_contract(case):
    sim = Simulation(
        case["model"],
        shape=tuple(case["shape"]),
        seed=case["seed"],
        initialize=False,
    )
    if case["init"] is None:
        sim.step(1)
    else:
        sim.initialize(case["init"])

    got = [sim.rng.random() for _ in range(case["draws"])]
    assert got == case["expect"], (
        f"{case['name']}: PRNG position after the operation does not match the "
        f"documented draw count"
    )


def test_random_states_default_density_consumes_one_draw_per_cell():
    """The `random_states` mask pass must not be drawn when density is 1.

    This is the regression test for a real divergence: the TypeScript engine
    consumed a full extra grid of draws here while Python did not.
    """
    shape = (6, 6)
    n = shape[0] * shape[1]
    a = Simulation("cyclic", shape=shape, seed=11, initialize=False)
    a.initialize({"type": "random_states"})
    after_init = [a.rng.random() for _ in range(3)]

    # Independent expectation: skip exactly n draws from a fresh seed.
    from uca_engine.core.rng import Mulberry32

    rng = Mulberry32(11)
    for _ in range(n):
        rng.random()
    assert after_init == [rng.random() for _ in range(3)]


def test_random_states_density_below_one_consumes_two_passes():
    shape = (6, 6)
    n = shape[0] * shape[1]
    a = Simulation("cyclic", shape=shape, seed=11, initialize=False)
    a.initialize({"type": "random_states", "density": 0.5})
    after_init = [a.rng.random() for _ in range(3)]

    from uca_engine.core.rng import Mulberry32

    rng = Mulberry32(11)
    for _ in range(2 * n):
        rng.random()
    assert after_init == [rng.random() for _ in range(3)]


def test_initialize_false_leaves_prng_untouched():
    """`initialize=False` is the contract that makes fixtures comparable."""
    a = Simulation("forest_fire", shape=(5, 5), seed=3, initialize=False)
    from uca_engine.core.rng import Mulberry32

    rng = Mulberry32(3)
    assert [a.rng.random() for _ in range(4)] == [rng.random() for _ in range(4)]
