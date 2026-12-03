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
from uca_engine.core.spec import load_library  # noqa: E402

FIXTURES = ROOT / "shared" / "fixtures"
MODELS = ROOT / "shared" / "models"
PATTERNS = ROOT / "shared" / "patterns"


def initial_from(model: dict, shape: tuple[int, ...], seed: int) -> list:
    rng = ref.Rng(seed)
    n = 1
    for s in shape:
        n *= s
    cfg = model.get("initialization") or {"type": "empty"}
    kind = cfg["type"]
    states = model["states"]
    if kind == "empty":
        return [0] * n
    if kind == "uniform":
        return [cfg.get("value", 1)] * n
    if kind == "random":
        d = float(cfg.get("density", 0.3))
        return [1 if rng.random() < d else 0 for _ in range(n)]
    if kind == "random_states":
        d = float(cfg.get("density", 1.0))
        out = []
        for _ in range(n):
            v = int(rng.random() * states)
            v = min(v, states - 1)
            if d < 1.0 and rng.random() >= d:
                v = 0
            out.append(v)
        return out
    if kind == "noise":
        amp = float(cfg.get("amplitude", 0.5))
        return [round(rng.random() * amp, 6) for _ in range(n)]
    if kind == "centered":
        w = int(cfg.get("width", 1))
        h = int(cfg.get("height", w))
        val = cfg.get("value", 1)
        grid = [0] * n
        if len(shape) == 1:
            start = (shape[0] - w) // 2
            for i in range(w):
                if 0 <= start + i < shape[0]:
                    grid[start + i] = val
        else:
            y0 = (shape[0] - h) // 2
            x0 = (shape[1] - w) // 2
            for y in range(h):
                for x in range(w):
                    yy, xx = y0 + y, x0 + x
                    if 0 <= yy < shape[0] and 0 <= xx < shape[1]:
                        grid[yy * shape[1] + xx] = val
        return grid
    if kind == "pattern":
        pat = json.loads((PATTERNS / f"{cfg['name']}.json").read_text())
        grid = [0] * n
        ox, oy = cfg.get("x", 0), cfg.get("y", 0)
        for cx, cy in pat["cells"]:
            x, y = ox + cx, oy + cy
            if 0 <= y < shape[0] and 0 <= x < shape[1]:
                grid[y * shape[1] + x] = cfg.get("value", 1)
        return grid
    raise ValueError(kind)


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
