"""Generate the PRNG draw-consumption fixture.

The cross-platform contract is not only "same seed gives same sequence", it is
also **how many draws each operation consumes**. Otherwise a model that
initialises stochastically and then steps stochastically would agree at
generation 0 and diverge at generation 1.

This generator computes the expected next values *independently* of either
engine: it advances the reference PRNG by the number of draws that
`docs/SEMANTICS.md` says the operation consumes, then records the following
six values. Both engines must reproduce them.

Usage:
    python scripts/gen_rng_fixtures.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import reference_impl as ref  # noqa: E402

FIXTURES = ROOT / "shared" / "fixtures"
DRAWS = 6
SEED = 7

# (name, model id, shape, init cfg or None for "step once", documented draw count)
CASES = [
    # --- initialization draw consumption ---------------------------------
    # random_states at the default density: one draw per cell.
    ("init_random_states_density_1", "cyclic", (8, 8), {"type": "random_states"}, 1),
    # random_states with density < 1: state draws, then a second mask pass.
    (
        "init_random_states_density_half",
        "cyclic",
        (8, 8),
        {"type": "random_states", "density": 0.5},
        2,
    ),
    # random binary fill: one draw per cell.
    (
        "init_random_density",
        "game_of_life",
        (8, 8),
        {"type": "random", "density": 0.25},
        1,
    ),
    # continuous noise: one draw per cell.
    ("init_noise", "lenia", (8, 8), {"type": "noise", "amplitude": 0.5}, 1),
    # --- per-step draw consumption of the stochastic rules ----------------
    # stochastic_fire: lightning pass + growth pass.
    ("step_forest_fire", "forest_fire", (8, 8), None, 2),
    # vegetation: mortality + growth + spread.
    ("step_vegetation", "vegetation", (8, 8), None, 3),
    # epidemic: recovery + infection.
    ("step_epidemic", "epidemic_sir", (8, 8), None, 2),
]


def main() -> None:
    cases = []
    for name, model, shape, init, grids in CASES:
        n = 1
        for s in shape:
            n *= s
        rng = ref.Rng(SEED)
        for _ in range(grids * n):
            rng.random()
        expect = [rng.random() for _ in range(DRAWS)]
        cases.append(
            {
                "name": name,
                "model": model,
                "shape": list(shape),
                "seed": SEED,
                "init": init,
                "draws": DRAWS,
                "expect": expect,
            }
        )

    payload = {
        "note": (
            "Each case constructs a simulation with initialize=false, then either "
            "initialises with 'init' or steps once, then reads the next 'draws' "
            "PRNG values. The expected values are computed by advancing the "
            "reference PRNG by the number of draws docs/SEMANTICS.md specifies, "
            "so this fixture pins draw *consumption*, not just sequence equality."
        ),
        "cases": cases,
    }
    FIXTURES.mkdir(parents=True, exist_ok=True)
    out = FIXTURES / "rng_consumption.json"
    out.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"wrote {out.relative_to(ROOT)} ({len(cases)} cases)")


if __name__ == "__main__":
    main()
