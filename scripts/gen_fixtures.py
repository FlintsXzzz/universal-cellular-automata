"""Generate shared cross-platform fixtures from the naive reference.

Usage:
    python scripts/gen_fixtures.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "python"))

import reference_impl as ref  # noqa: E402
import reference_init  # noqa: E402
from uca_engine.core.spec import load_library  # noqa: E402

FIXTURES = ROOT / "shared" / "fixtures"
MODELS = ROOT / "shared" / "models"
PATTERNS = ROOT / "shared" / "patterns"


def initial_from(
    model: dict, shape: tuple[int, ...], seed: int, cfg: dict | None = None
) -> list:
    """Build an initial grid with the normative oracle and PRNG draw order.

    ``reference_init.initial_grid`` draws ``random_states`` in two full passes
    (every cell state, then a keep mask when density < 1), matching both
    engines. Duplicating the logic here previously interleaved the two passes
    and produced fixtures no engine could replay.
    """
    cfg = cfg if cfg is not None else (model.get("initialization") or {"type": "empty"})
    grid, _draws = reference_init.initial_grid(model, shape, cfg, seed)
    return grid


def pattern_grid(shape, name, ox=0, oy=0, value=1):
    pat = json.loads((PATTERNS / f"{name}.json").read_text())
    grid = [0] * (shape[0] * shape[1])
    for cx, cy in pat["cells"]:
        x, y = ox + cx, oy + cy
        if 0 <= y < shape[0] and 0 <= x < shape[1]:
            grid[y * shape[1] + x] = value
    return grid


def write_case(model, case_id, shape, initial, generations, seed=0, note=""):
    frames = ref.run(model, shape, initial, generations, seed=seed)
    payload = {
        "model": model["id"],
        "case": case_id,
        "note": note,
        "shape": list(shape),
        "seed": seed,
        "dtype": model.get("dtype", "int32"),
        "update": model["update"],
        "boundary": model["boundary"],
        "generations": generations,
        "initial": initial,
        "frames": frames,
    }
    out = FIXTURES / model["id"] / f"{case_id}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, separators=(",", ":")))
    return out


def main() -> None:
    lib = load_library(MODELS)
    manifest = []

    specs = [
        # (model_id, case_id, shape, generations, seed, custom initial builder)
        (
            "game_of_life",
            "blinker",
            (5, 5),
            4,
            0,
            lambda m, s, sd: pattern_grid(s, "blinker", 1, 2),
        ),
        (
            "game_of_life",
            "glider",
            (12, 12),
            8,
            0,
            lambda m, s, sd: pattern_grid(s, "glider", 1, 1),
        ),
        (
            "game_of_life",
            "glider_periodic",
            (12, 12),
            8,
            0,
            lambda m, s, sd: pattern_grid(s, "glider", 9, 9),
        ),
        (
            "game_of_life",
            "gosper_gun",
            (40, 24),
            30,
            0,
            lambda m, s, sd: pattern_grid(s, "gosper_glider_gun", 1, 1),
        ),
        (
            "game_of_life",
            "r_pentomino",
            (24, 24),
            20,
            0,
            lambda m, s, sd: pattern_grid(s, "r_pentomino", 11, 11),
        ),
        ("game_of_life", "random24", (24, 18), 10, 7, None),
        ("highlife", "random", (20, 20), 8, 3, None),
        ("seeds", "random", (20, 20), 6, 5, None),
        ("day_and_night", "random", (20, 20), 6, 11, None),
        ("brians_brain", "random", (20, 20), 8, 13, None),
        ("star_wars", "random", (20, 20), 8, 17, None),
        ("immigration", "random", (20, 20), 8, 19, None),
        ("rule30", "single_seed", (41,), 20, 0, None),
        ("rule90", "single_seed", (41,), 20, 0, None),
        ("rule110", "single_seed", (41,), 20, 0, None),
        ("rule184", "random", (41,), 20, 23, None),
        ("cyclic", "random", (20, 20), 10, 29, None),
        ("forest_fire", "random", (20, 20), 10, 31, None),
        ("majority", "random", (20, 20), 6, 37, None),
        ("excitable_media", "random", (20, 20), 10, 41, None),
        ("totalistic_demo", "random", (20, 20), 6, 43, None),
        ("epidemic_sir", "random", (20, 20), 12, 47, None),
        ("rock_paper_scissors", "random", (20, 20), 10, 53, None),
        ("vegetation", "random", (20, 20), 10, 59, None),
        ("lenia", "noise", (24, 24), 3, 61, None),
    ]

    for model_id, case_id, shape, gens, seed, builder in specs:
        model = lib[model_id]
        initial = (
            builder(model, shape, seed) if builder else initial_from(model, shape, seed)
        )
        path = write_case(model, case_id, shape, initial, gens, seed=seed)
        manifest.append(
            {
                "model": model_id,
                "case": case_id,
                "path": str(path.relative_to(FIXTURES)),
            }
        )
        print(f"wrote {path.relative_to(ROOT)} ({gens} gens)")

    # Boundary-condition variants of Game of Life.
    gol = lib["game_of_life"]
    for boundary in ("periodic", "reflective", "clamp"):
        variant = {**gol, "boundary": boundary, "id": "game_of_life"}
        initial = pattern_grid((10, 10), "glider", 8, 8)
        frames = ref.run(variant, (10, 10), initial, 10, seed=0)
        payload = {
            "model": "game_of_life",
            "case": f"boundary_{boundary}",
            "note": f"boundary condition {boundary}",
            "shape": [10, 10],
            "seed": 0,
            "dtype": "int32",
            "update": "synchronous",
            "boundary": boundary,
            "generations": 10,
            "initial": initial,
            "frames": frames,
        }
        out = FIXTURES / "game_of_life" / f"boundary_{boundary}.json"
        out.write_text(json.dumps(payload, separators=(",", ":")))
        manifest.append(
            {
                "model": "game_of_life",
                "case": f"boundary_{boundary}",
                "path": str(out.relative_to(FIXTURES)),
            }
        )
        print(f"wrote {out.relative_to(ROOT)}")

    # Update-strategy variants (sequential / random order).
    for update in ("sequential", "random"):
        variant = {**gol, "update": update}
        initial = pattern_grid((10, 10), "glider", 2, 2)
        frames = ref.run(variant, (10, 10), initial, 6, seed=101)
        payload = {
            "model": "game_of_life",
            "case": f"update_{update}",
            "note": f"update strategy {update}",
            "shape": [10, 10],
            "seed": 101,
            "dtype": "int32",
            "update": update,
            "boundary": "dead",
            "generations": 6,
            "initial": initial,
            "frames": frames,
        }
        out = FIXTURES / "game_of_life" / f"update_{update}.json"
        out.write_text(json.dumps(payload, separators=(",", ":")))
        manifest.append(
            {
                "model": "game_of_life",
                "case": f"update_{update}",
                "path": str(out.relative_to(FIXTURES)),
            }
        )
        print(f"wrote {out.relative_to(ROOT)}")

    # Initialisation fixtures: prove init parity independently of stepping.
    init_cases = []
    for model_id in ("game_of_life", "cyclic", "lenia", "rule30"):
        model = lib[model_id]
        shape = (16, 16) if model["dimensions"] == 2 else (33,)
        for seed in (0, 12345):
            data = initial_from(model, shape, seed)
            init_cases.append(
                {
                    "model": model_id,
                    "shape": list(shape),
                    "seed": seed,
                    "init": model.get("initialization"),
                    "data": data,
                }
            )
    # Pin the two-pass draw order of random_states with density < 1: all state
    # draws first, then one full keep-mask pass.
    mask_cfg = {"type": "random_states", "density": 0.5}
    init_cases.append(
        {
            "model": "cyclic",
            "shape": [16, 16],
            "seed": 12345,
            "init": mask_cfg,
            "data": initial_from(lib["cyclic"], (16, 16), 12345, mask_cfg),
        }
    )
    (FIXTURES / "initialization.json").write_text(
        json.dumps(init_cases, separators=(",", ":"))
    )
    print(f"wrote {FIXTURES / 'initialization.json'}")

    (FIXTURES / "manifest.json").write_text(
        json.dumps({"cases": manifest, "version": "1.0"}, indent=2)
    )
    print(f"\n{len(manifest)} step fixtures + {len(init_cases)} init fixtures")


if __name__ == "__main__":
    main()
