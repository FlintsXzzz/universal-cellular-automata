"""Measure the Python engine. Prints a markdown table to stdout.

No optimisation is attempted here: this exists so that performance claims in
DELIVERY_REPORT.md are measurements, not estimates.

    python/.venv/bin/python scripts/bench.py
"""

from __future__ import annotations

import json
import math
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from uca_engine import Simulation  # noqa: E402
from uca_engine.models import get_model  # noqa: E402

CASES = [
    # (label, model id, shape, update, steps)
    ("life/120x80", "game_of_life", (80, 120), "synchronous", 200),
    ("life/400x300", "game_of_life", (300, 400), "synchronous", 60),
    ("life/1000x1000", "game_of_life", (1000, 1000), "synchronous", 15),
    ("life/120x80 seq", "game_of_life", (80, 120), "sequential", 40),
    ("brian/400x300", "brians_brain", (300, 400), "synchronous", 60),
    ("fire/400x300", "forest_fire", (300, 400), "synchronous", 60),
    ("rps/400x300", "rock_paper_scissors", (300, 400), "synchronous", 60),
    ("cyclic/200x200", "cyclic", (200, 200), "synchronous", 60),
    ("lenia/100x100", "lenia", (100, 100), "synchronous", 20),
    ("rule110/1x40000", "rule110", (40000,), "synchronous", 60),
]


def bench(model_id: str, shape: tuple[int, ...], update: str, steps: int) -> dict:
    raw = get_model(model_id)
    if isinstance(raw, str):
        raw = json.loads(Path(raw).read_text())
    model = json.loads(json.dumps(raw))
    model["update"] = update

    sim = Simulation(model, shape=list(shape), seed=12345)
    sim.randomize(0.3)

    # warm up so first-call allocation does not dominate the measurement
    for _ in range(3):
        sim.step()

    samples: list[float] = []
    for _ in range(steps):
        t0 = time.perf_counter()
        sim.step()
        samples.append((time.perf_counter() - t0) * 1000.0)

    cells = sim.grid.size
    mean_ms = statistics.fmean(samples)
    return {
        "cells": cells,
        "mean_ms": mean_ms,
        "median_ms": statistics.median(samples),
        "p95_ms": sorted(samples)[max(0, math.ceil(len(samples) * 0.95) - 1)],
        "steps_per_s": 1000.0 / mean_ms,
        "cells_per_s": cells / (mean_ms / 1000.0),
        "population": int(sim.statistics()["population"]),
    }


def main() -> int:
    print(f"numpy {__import__('numpy').__version__}, python {sys.version.split()[0]}")
    print()
    print("| case | cells | mean ms/step | p95 ms | steps/s | Mcells/s | population |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for label, model_id, shape, update, steps in CASES:
        r = bench(model_id, shape, update, steps)
        print(
            f"| {label} | {r['cells']:,} | {r['mean_ms']:.2f} | {r['p95_ms']:.2f} "
            f"| {r['steps_per_s']:.1f} | {r['cells_per_s'] / 1e6:.2f} | {r['population']:,} |"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
