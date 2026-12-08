"""Run parity cases on the Python engine and emit frames as JSON.

Usage:
    python scripts/parity_run.py <cases.json> <out.json> [case-id ...]

The initial grid is supplied explicitly through the ``from_array``
initialization so that initialization is not re-exercised here (it is covered
by the existing fixture/initialization tests).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TypedDict

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
# Importing this module (the parity test does) must not mutate sys.path; the
# test harness already provides the engine path. Only the CLI needs it.
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "python"))

from uca_engine.core.simulation import Simulation  # noqa: E402


class CaseResult(TypedDict, total=False):
    frames: list
    generation: int
    rngState: int
    error: str
    unsupported: str


def flat(sim: Simulation) -> list[int] | list[float]:
    if sim.dtype is np.float32:
        return [float(v) for v in sim.grid.reshape(-1)]
    return [int(v) for v in sim.grid.reshape(-1)]


def run_case(case: dict) -> CaseResult:
    if case.get("unsupported"):
        return {"unsupported": case["unsupported"]}
    sim = Simulation(
        case["model"],
        shape=case["shape"],
        seed=int(case["seed"]),
        initialize=False,
    )
    if case.get("init") is not None:
        sim.initialize(case["init"])
        return {
            "frames": [flat(sim)],
            "generation": sim.generation,
            "rngState": sim.rng.get_state(),
        }
    sim.initialize({"type": "from_array", "data": case["initial"]})
    frames = []
    for _ in range(int(case["generations"])):
        sim.step()
        frames.append(flat(sim))
    return {"frames": frames, "generation": sim.generation}


def run_cases(cases: list[dict], only: set[str] | None = None) -> dict[str, CaseResult]:
    out: dict[str, dict] = {}
    for case in cases:
        cid = case["id"]
        if only is not None and cid not in only:
            continue
        try:
            out[cid] = run_case(case)
        except Exception as exc:  # noqa: BLE001 - recorded, not hidden
            out[cid] = {"error": f"{type(exc).__name__}: {exc}"}
    return out


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    cases = json.loads(Path(argv[1]).read_text())["cases"]
    only = set(argv[3:]) or None
    payload = {"engine": "python", "results": run_cases(cases, only)}
    Path(argv[2]).write_text(json.dumps(payload))
    print(f"python: {len(payload['results'])} cases -> {argv[2]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
