"""Three-way parity check: Python engine, TypeScript engine, naive reference.

Usage:
    python scripts/parity_check.py <cases.json> [--out results.json]
                                   [--only id ...]

Exit code 0 when every case is EXACT (int) or within tolerance (float) across
all three oracles, or explicitly UNSUPPORTED; 1 on any divergence or error.
A reference exception is always an ERROR, never two-engine agreement. For
initialization cases the engines' post-init PRNG state is also checked against
a local generator advanced by the oracle's draw count.

The work lives in ``parity_evidence`` (evaluation) and ``parity_runners`` (one
Adapter per engine); this module is only the CLI.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from parity_evidence import evaluate, summarize
from parity_runners import default_runners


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
    rows = evaluate(cases, default_runners(cases_path), only=only or None)
    counts = summarize(rows)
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
