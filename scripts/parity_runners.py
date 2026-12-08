"""One Adapter per engine behind the small Runner Interface.

The Interface is ``run(cases, only) -> {case_id: CaseResult}``. Each Adapter
hides its own transport: in-process for Python and the reference, a
``vite-node`` subprocess for TypeScript. Callers never learn those details.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Protocol, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "python"))

import reference_impl as ref  # noqa: E402
import reference_init  # noqa: E402
from parity_model import CaseResult, ParityCase  # noqa: E402
from parity_run import run_cases as run_python_cases  # noqa: E402


class Runner(Protocol):
    name: str

    def run(
        self,
        cases: Sequence[ParityCase],
        only: set[str] | None = None,
    ) -> dict[str, CaseResult]: ...


class PythonRunner:
    """Runs the Python engine in-process."""

    name = "python"

    def run(
        self, cases: Sequence[ParityCase], only: set[str] | None = None
    ) -> dict[str, CaseResult]:
        return run_python_cases(list(cases), only)


def run_reference_raw(case: ParityCase) -> CaseResult:
    """Reference frames without the 6dp serialisation rounding.

    ``reference_impl.run`` rounds float frames to 6 decimals for fixtures;
    comparing two independently rounded values can cross the 1e-6 contract
    boundary even when the unrounded values agree. The parity harness therefore
    compares unrounded frames and keeps rounding only for fixtures.
    """
    rng = ref.Rng(int(case["seed"]))
    if case.get("unsupported"):
        return {"unsupported": case["unsupported"]}
    if case.get("init") is not None:
        flat, draws = reference_init.initial_grid(
            case["model"], case["shape"], case["init"], int(case["seed"])
        )
        return {"frames": [[float(v) for v in flat]], "draws": draws}
    grid = ref.make_grid(case["shape"], case["initial"])
    frames = []
    for generation in range(int(case["generations"])):
        grid = ref.step(grid, case["model"], rng, generation)
        frames.append([float(v) for v in ref.flatten(grid)])
    return {"frames": frames}


class ReferenceRunner:
    """Runs the independent naive oracle in-process."""

    name = "reference"

    def run(
        self, cases: Sequence[ParityCase], only: set[str] | None = None
    ) -> dict[str, CaseResult]:
        out: dict[str, CaseResult] = {}
        for case in cases:
            cid = case["id"]
            if only is not None and cid not in only:
                continue
            try:
                out[cid] = run_reference_raw(case)
            except Exception as exc:  # noqa: BLE001 - recorded, not hidden
                out[cid] = {"error": f"{type(exc).__name__}: {exc}"}
        return out


class TypeScriptRunner:
    """Runs the TypeScript engine through ``vite-node`` in a subprocess."""

    name = "typescript"

    def __init__(self, cases_path: Path) -> None:
        self.cases_path = Path(cases_path)

    def run(
        self, cases: Sequence[ParityCase], only: set[str] | None = None
    ) -> dict[str, CaseResult]:
        del cases  # the subprocess reads the cases file itself
        ts_out = Path(tempfile.mkdtemp(prefix="uca-parity-")) / "ts.json"
        cmd = [
            str(ROOT / "web" / "node_modules" / ".bin" / "vite-node"),
            str(ROOT / "web" / "scripts" / "parity_run.ts"),
            str(self.cases_path),
            str(ts_out),
        ]
        if only:
            cmd.extend(sorted(only))
        proc = subprocess.run(cmd, cwd=ROOT / "web", capture_output=True, text=True)
        if proc.returncode != 0 or not ts_out.exists():
            raise RuntimeError(
                "typescript runner failed\n"
                f"exit={proc.returncode}\nstdout={proc.stdout}\nstderr={proc.stderr}"
            )
        return json.loads(ts_out.read_text())["results"]


def default_runners(cases_path: Path) -> list[Runner]:
    return [PythonRunner(), TypeScriptRunner(cases_path), ReferenceRunner()]
