"""Three-way parity check: Python engine, TypeScript engine, naive reference.

Usage:
    python scripts/parity_check.py <cases.json> [--out results.json]
                                   [--ts-out ts.json] [--only id ...]

Exit code 0 when every case is EXACT (int) or within tolerance (float) across
all three oracles, or explicitly UNSUPPORTED; 1 on any divergence or error.
A reference exception is always an ERROR, never two-engine agreement. For
initialization cases the engines' post-init PRNG state is also checked against
a local generator advanced by the oracle's draw count.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "python"))

import reference_impl as ref  # noqa: E402
import reference_init  # noqa: E402
from parity_run import run_cases as run_python  # noqa: E402

FLOAT_TOL = 1e-6


def run_reference_raw(case: dict) -> dict:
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


def run_reference(cases: list[dict], only: set[str] | None) -> dict:
    out = {}
    for case in cases:
        cid = case["id"]
        if only is not None and cid not in only:
            continue
        try:
            out[cid] = run_reference_raw(case)
        except Exception as exc:  # noqa: BLE001
            out[cid] = {"error": f"{type(exc).__name__}: {exc}"}
    return out


def run_typescript(cases_path: Path, only: set[str] | None) -> dict:
    ts_out = Path(tempfile.mkdtemp(prefix="uca-parity-")) / "ts.json"
    cmd = [
        str(ROOT / "web" / "node_modules" / ".bin" / "vite-node"),
        str(ROOT / "web" / "scripts" / "parity_run.ts"),
        str(cases_path),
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


def coord_of(flat: int, shape: list[int]) -> list[int]:
    out = []
    for dim in reversed(shape):
        out.append(flat % dim)
        flat //= dim
    return list(reversed(out))


def compare_frames(
    shape: list[int], a: list[list[float]], b: list[list[float]], tol: float
) -> dict | None:
    if len(a) != len(b):
        return {"kind": "frame_count", "a": len(a), "b": len(b)}
    worst = 0.0
    first = None
    for g, (fa, fb) in enumerate(zip(a, b)):
        if len(fa) != len(fb):
            return {"kind": "cell_count", "generation": g, "a": len(fa), "b": len(fb)}
        for i, (va, vb) in enumerate(zip(fa, fb)):
            if tol == 0:
                bad = va != vb
                diff = abs(va - vb)
            else:
                diff = abs(float(va) - float(vb))
                bad = diff > tol
            if bad and first is None:
                first = {
                    "kind": "cell",
                    "generation": g,
                    "index": i,
                    "coord": coord_of(i, shape),
                    "a": va,
                    "b": vb,
                    "diff": diff,
                }
            worst = max(worst, diff)
    if first is not None:
        first["max_abs_diff"] = worst
        return first
    return None


def compare(
    cases: list[dict], python: dict, typescript: dict, reference: dict
) -> list[dict]:
    rows = []
    for case in cases:
        cid = case["id"]
        tol = FLOAT_TOL if case["dtype"] == "float32" else 0.0
        py = python.get(cid, {})
        ts = typescript.get(cid, {})
        rf = reference.get(cid, {})
        row = {
            "id": cid,
            "rule": case["rule"],
            "dtype": case["dtype"],
            "boundary": case["boundary"],
            "update": case["update"],
            "dimensions": len(case["shape"]),
            "shape": case["shape"],
            "tolerance": tol,
            "errors": {},
            "divergences": {},
        }
        if case.get("unsupported"):
            row["status"] = "UNSUPPORTED"
            row["note"] = case["unsupported"]
            rows.append(row)
            continue
        for name, res in (("python", py), ("typescript", ts), ("reference", rf)):
            if "error" in res:
                row["errors"][name] = res["error"]

        pairs = [
            ("python", py, "reference", rf),
            ("typescript", ts, "reference", rf),
            ("python", py, "typescript", ts),
        ]
        for an, a, bn, b in pairs:
            if "error" in a or "error" in b:
                continue
            d = compare_frames(case["shape"], a["frames"], b["frames"], tol)
            if d is not None:
                d["a_engine"] = an
                d["b_engine"] = bn
                row["divergences"][f"{an}_vs_{bn}"] = d

        # The initialization oracle also reports how many PRNG draws the
        # configuration consumes. Check the engines' post-initialization state
        # against a local Mulberry32 advanced by exactly that many draws; an
        # agreeing grid with the wrong draw count would diverge on the next
        # stochastic step.
        if case.get("init") is not None and "error" not in rf and "draws" in rf:
            draws = int(rf["draws"])
            row["draws"] = draws
            expected = ref.Rng(int(case["seed"]))
            for _ in range(draws):
                expected.random()
            for name, res in (("python", py), ("typescript", ts)):
                if "error" in res:
                    continue
                actual = res.get("rngState")
                if actual != expected.a:
                    row["divergences"][f"{name}_rng_state"] = {
                        "kind": "rng_state",
                        "draws": draws,
                        "expected": expected.a,
                        "actual": actual,
                    }

        if row["errors"]:
            row["status"] = "ERROR"
        elif row["divergences"]:
            row["status"] = "DIVERGENT"
        else:
            row["status"] = "TOLERANCE" if tol else "EXACT"
        rows.append(row)
    return rows


def main(argv: list[str]) -> int:
    args = argv[1:]
    if not args:
        print(__doc__, file=sys.stderr)
        return 2
    cases_path = Path(args[0]).resolve()
    out_path = None
    only: set[str] = set()
    i = 1
    while i < len(args):
        if args[i] == "--out":
            out_path = Path(args[i + 1])
            i += 2
        elif args[i] == "--only":
            i += 1
            while i < len(args) and not args[i].startswith("--"):
                only.add(args[i])
                i += 1
        else:
            raise SystemExit(f"unknown argument {args[i]}")
    cases = json.loads(cases_path.read_text())["cases"]
    sel = only or None
    python = run_python(cases, sel)
    reference = run_reference(cases, sel)
    typescript = run_typescript(cases_path, sel)
    rows = compare(
        [c for c in cases if sel is None or c["id"] in sel],
        python,
        typescript,
        reference,
    )

    counts: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    payload = {
        "cases": len(rows),
        "counts": counts,
        "results": rows,
        "engines": {
            "python": "uca_engine in-process",
            "typescript": "vite-node web/scripts/parity_run.ts",
            "reference": "scripts/reference_impl.py",
        },
    }
    if out_path:
        out_path.write_text(json.dumps(payload, indent=2))

    print(f"cases: {len(rows)}  counts: {counts}")
    for row in rows:
        if row["status"] in ("EXACT", "TOLERANCE"):
            continue
        print(
            f"\n[{row['status']}] {row['id']}  shape={row['shape']} rule={row['rule']}"
        )
        for name, err in row["errors"].items():
            print(f"  {name} error: {err}")
        for pair, d in row["divergences"].items():
            print(f"  {pair}: {d}")
    return 0 if set(counts) <= {"EXACT", "TOLERANCE", "UNSUPPORTED"} else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
