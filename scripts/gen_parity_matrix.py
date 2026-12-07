"""Generate docs/research/PARITY_MATRIX.json from the parity case suite.

Runs the same three engines as ``scripts/parity_check.py`` and records one row
per tested configuration. Statuses are restricted to the vocabulary defined in
``docs/research/PARITY_SPEC.md``.

Usage:
    python scripts/gen_parity_matrix.py [--out docs/research/PARITY_MATRIX.json]
    python scripts/gen_parity_matrix.py --check

``--check`` re-runs the three oracles and compares the derived evidence with
the committed matrix. Machine-specific environment metadata is ignored so the
gate detects row/status drift, not host version changes.
"""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "python"))

import parity_check  # noqa: E402

CASES = ROOT / "shared" / "parity" / "cases.json"
OUT = ROOT / "docs" / "research" / "PARITY_MATRIX.json"


def tool_version(cmd: list[str], cwd: Path) -> str:
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        return (proc.stdout or proc.stderr).strip().splitlines()[0]
    except Exception:  # noqa: BLE001
        return "unavailable"


def environment() -> dict:
    import numpy as np

    return {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "node": tool_version(["node", "--version"], ROOT),
        "vitest": "2.1.9",
        "engines": {
            "python": "uca_engine in-process",
            "typescript": "vite-node web/scripts/parity_run.ts",
            "reference": "scripts/reference_impl.py (unrounded frames); "
            "scripts/reference_init.py for initialization",
        },
    }


def evidence(row: dict, case: dict) -> str:
    gens = case["generations"]
    if row["status"] == "UNSUPPORTED":
        return (
            f"out of normative contract: {row.get('note', case.get('unsupported', ''))}"
        )
    if row["status"] == "ERROR":
        errs = "; ".join(f"{k}: {v}" for k, v in row["errors"].items())
        return f"engine error after conversion: {errs}"
    if row["status"] == "DIVERGENT":
        d = next(iter(row["divergences"].values()))
        return (
            f"first divergence at generation {d.get('generation')} "
            f"coord {d.get('coord')}: {d.get('a_engine')}={d.get('a')} "
            f"vs {d.get('b_engine')}={d.get('b')}"
        )
    if row["status"] == "TOLERANCE":
        return (
            f"three-way agreement over {gens} generations within "
            f"max|delta| <= {row['tolerance']:g}"
        )
    if case.get("category") == "initialization":
        return "three-way agreement on the initialized grid and PRNG draw count"
    return f"three-way byte-exact agreement over {gens} generations"


def main(argv: list[str]) -> int:
    out_path = OUT
    if "--out" in argv:
        out_path = Path(argv[argv.index("--out") + 1])
    check = "--check" in argv
    cases = json.loads(CASES.read_text())["cases"]
    python = parity_check.run_python(cases, None)
    reference = parity_check.run_reference(cases, None)
    typescript = parity_check.run_typescript(CASES, None)
    rows = parity_check.compare(cases, python, typescript, reference)
    by_id = {c["id"]: c for c in cases}

    matrix_rows = []
    for row in rows:
        case = by_id[row["id"]]
        matrix_rows.append(
            {
                "id": row["id"],
                "category": case.get("category", "rule"),
                "rule": row["rule"],
                "boundary": case["boundary"],
                "update_mode": case["update"],
                "dimension": row["dimensions"],
                "shape": row["shape"],
                "dtype": row["dtype"],
                "generations": case["generations"],
                "comparison": "none" if row["status"] == "UNSUPPORTED" else "three_way",
                "tolerance": row["tolerance"],
                "status": row["status"],
                "init_type": (case.get("init") or {}).get("type"),
                "test_id": (
                    f"python/tests/test_parity.py::test_python_matches_reference"
                    f"[{row['id']}]"
                ),
                "web_test_id": (
                    f"web/tests/parity.test.ts::matches the reference [{row['id']}]"
                ),
                "evidence": evidence(row, case),
            }
        )

    counts = Counter(r["status"] for r in matrix_rows)
    by_rule = Counter(r["rule"] for r in matrix_rows)
    by_dim = Counter(str(r["dimension"]) for r in matrix_rows)
    by_update = Counter(r["update_mode"] for r in matrix_rows)
    by_dtype = Counter(r["dtype"] for r in matrix_rows)
    by_boundary = Counter(r["boundary"] for r in matrix_rows)

    payload = {
        "version": "1.0",
        "scope": (
            "Tested configurations in shared/parity/cases.json. Each row is a "
            "concrete case, not a claim about untested combinations of the same "
            "dimensions; coverage limits are enumerated in "
            "PARITY_GAP_ANALYSIS.md."
        ),
        "status_vocabulary": [
            "EXACT",
            "TOLERANCE",
            "MODE_SPECIFIC",
            "DIVERGENT",
            "UNTESTED",
            "UNSUPPORTED",
        ],
        "environment": environment(),
        "summary": {
            "cases": len(matrix_rows),
            "counts": dict(sorted(counts.items())),
            "by_rule": dict(sorted(by_rule.items())),
            "by_dimension": dict(sorted(by_dim.items())),
            "by_update_mode": dict(sorted(by_update.items())),
            "by_dtype": dict(sorted(by_dtype.items())),
            "by_boundary": dict(sorted(by_boundary.items())),
        },
        "known_limitations": [
            "sequential and random modes are compared within the same mode, as "
            "required by docs/SEMANTICS.md",
            "float32 comparison tolerance is 1e-6; integer comparison is exact",
            "UNSUPPORTED rows are out-of-contract initialization configurations; "
            "they are not divergences",
            "coverage is concrete tested configurations, not the full combinatorial space",
            "3D rendering slices and initialization edge cases beyond listed rows "
            "remain documented in PARITY_GAP_ANALYSIS.md",
        ],
        "rows": matrix_rows,
    }
    if check:
        if not out_path.exists():
            print(f"parity matrix missing: {out_path}", file=sys.stderr)
            return 1
        current = json.loads(out_path.read_text())
        # Environment metadata records the host that produced the matrix; it
        # is not evidence and may legitimately differ on another machine.
        derived = {k: v for k, v in payload.items() if k != "environment"}
        committed = {k: v for k, v in current.items() if k != "environment"}
        if derived != committed:
            stale = [k for k in derived if derived[k] != committed.get(k)]
            print(
                f"parity matrix is stale ({', '.join(stale)}); regenerate with "
                "python scripts/gen_parity_matrix.py",
                file=sys.stderr,
            )
            return 1
        print(
            f"parity matrix up to date: {len(matrix_rows)} rows  counts={dict(counts)}"
        )
    else:
        out_path.write_text(json.dumps(payload, indent=2) + "\n")
        print(f"wrote {len(matrix_rows)} rows to {out_path}  counts={dict(counts)}")
    return 0 if set(counts) <= {"EXACT", "TOLERANCE", "UNSUPPORTED"} else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
