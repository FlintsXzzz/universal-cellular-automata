"""Evaluate parity cases across engines and classify each row.

This is the single evaluator used by the CLI gate and by the matrix generator,
so the published evidence cannot disagree with the gate.
"""

from __future__ import annotations

from typing import Sequence

import reference_impl as ref
from parity_model import CaseResult, Divergence, ParityCase, ParityRow
from parity_runners import Runner

FLOAT_TOL = 1e-6
ENGINE_NAMES = ("python", "typescript", "reference")


def coord_of(flat: int, shape: list[int]) -> list[int]:
    out = []
    for dim in reversed(shape):
        out.append(flat % dim)
        flat //= dim
    return list(reversed(out))


def compare_frames(
    shape: list[int], a: list[list[float]], b: list[list[float]], tol: float
) -> Divergence | None:
    if len(a) != len(b):
        return {"kind": "frame_count", "a": len(a), "b": len(b)}
    worst = 0.0
    first: Divergence | None = None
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


def _empty_row(case: ParityCase, tol: float) -> ParityRow:
    return {
        "id": case["id"],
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


def _compare_pairs(
    row: ParityRow,
    case: ParityCase,
    results: dict[str, dict[str, CaseResult]],
    tol: float,
) -> None:
    pairs = [
        ("python", "reference"),
        ("typescript", "reference"),
        ("python", "typescript"),
    ]
    for a_name, b_name in pairs:
        a = results[a_name].get(case["id"], {})
        b = results[b_name].get(case["id"], {})
        if "error" in a or "error" in b:
            continue
        d = compare_frames(case["shape"], a["frames"], b["frames"], tol)
        if d is not None:
            d["a_engine"] = a_name
            d["b_engine"] = b_name
            row["divergences"][f"{a_name}_vs_{b_name}"] = d


def _check_draw_state(
    row: ParityRow,
    case: ParityCase,
    results: dict[str, dict[str, CaseResult]],
) -> None:
    """Verify post-init PRNG state against the oracle's draw count.

    An agreeing grid with the wrong draw count would diverge on the next
    stochastic step, so the count is part of the comparison.
    """
    rf = results["reference"].get(case["id"], {})
    if case.get("init") is None or "error" in rf or "draws" not in rf:
        return
    draws = int(rf["draws"])
    row["draws"] = draws
    expected = ref.Rng(int(case["seed"]))
    for _ in range(draws):
        expected.random()
    for name in ("python", "typescript"):
        res = results[name].get(case["id"], {})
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


def _status(row: ParityRow, tol: float) -> str:
    if row["errors"]:
        return "ERROR"
    if row["divergences"]:
        return "DIVERGENT"
    return "TOLERANCE" if tol else "EXACT"


def evaluate(
    cases: Sequence[ParityCase],
    runners: Sequence[Runner],
    tolerance: float = FLOAT_TOL,
    only: set[str] | None = None,
) -> list[ParityRow]:
    results = {runner.name: runner.run(cases, only) for runner in runners}
    rows: list[ParityRow] = []
    for case in cases:
        if only is not None and case["id"] not in only:
            continue
        tol = tolerance if case["dtype"] == "float32" else 0.0
        row = _empty_row(case, tol)
        if case.get("unsupported"):
            row["status"] = "UNSUPPORTED"
            row["note"] = case["unsupported"]
            rows.append(row)
            continue
        for name in ENGINE_NAMES:
            res = results[name].get(case["id"], {})
            if "error" in res:
                row["errors"][name] = res["error"]
        _compare_pairs(row, case, results, tol)
        _check_draw_state(row, case, results)
        row["status"] = _status(row, tol)
        rows.append(row)
    return rows


def summarize(rows: Sequence[ParityRow]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        status = row["status"]
        counts[status] = counts.get(status, 0) + 1
    return dict(sorted(counts.items()))
