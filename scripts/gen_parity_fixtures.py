"""Generate the permanent cross-engine parity fixtures.

Outputs (from the independent ``reference_impl.py`` oracle):

* ``shared/parity/cases.json``    - model + initial grid + seed + generations
* ``shared/parity/expected.json`` - reference frames for every case the
  reference implements, plus PRNG draw counts for initialization cases.

Cases whose behavior the normative contract excludes (3D centered, integer
noise, 3D patterns) are recorded under ``out_of_contract`` and reported as
UNSUPPORTED, never compared. Cases the reference cannot implement are listed
under ``unsupported``; today that list is expected to be empty because the
naive reference implements all 13 rule types including ``expression``.

Usage:
    python scripts/gen_parity_fixtures.py          # write
    python scripts/gen_parity_fixtures.py --check  # verify byte-identical
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import parity_cases  # noqa: E402
import parity_runners  # noqa: E402
import reference_impl  # noqa: E402

OUT_DIR = ROOT / "shared" / "parity"
CASES_PATH = OUT_DIR / "cases.json"
EXPECTED_PATH = OUT_DIR / "expected.json"


def build() -> tuple[dict, dict]:
    cases = parity_cases.build_cases()
    expected = []
    unsupported = []
    out_of_contract = []
    for case in cases:
        if case.get("unsupported"):
            out_of_contract.append({"id": case["id"], "reason": case["unsupported"]})
            continue
        try:
            result = parity_runners.run_reference_raw(case)
        except Exception as exc:  # noqa: BLE001
            unsupported.append({"id": case["id"], "error": str(exc)})
            continue
        entry = {
            "id": case["id"],
            "dtype": case["dtype"],
            "shape": case["shape"],
            "frames": result["frames"],
        }
        if "draws" in result:
            entry["draws"] = result["draws"]
        expected.append(entry)
    return (
        {"version": "1.0", "cases": cases},
        {
            "version": "1.0",
            "oracle": "scripts/reference_impl.py (unrounded frames); "
            "scripts/reference_init.py for initialization",
            "cases": expected,
            "unsupported": unsupported,
            "out_of_contract": out_of_contract,
        },
    )


def dump(obj: dict) -> str:
    return json.dumps(obj, separators=(",", ":")) + "\n"


def main(argv: list[str]) -> int:
    check = len(argv) == 2 and argv[1] == "--check"
    if len(argv) > 1 and not check:
        print("usage: gen_parity_fixtures.py [--check]", file=sys.stderr)
        return 2
    cases, expected = build()
    cases_text = dump(cases)
    expected_text = dump(expected)
    if check:
        ok = True
        for path, text in ((CASES_PATH, cases_text), (EXPECTED_PATH, expected_text)):
            if not path.exists() or path.read_text() != text:
                print(f"  not reproducible: {path.relative_to(ROOT)}", file=sys.stderr)
                ok = False
        if ok:
            print(
                f"  byte-identical: {len(cases['cases'])} cases, "
                f"{len(expected['cases'])} reference-backed, "
                f"{len(expected['unsupported'])} oracle gaps, "
                f"{len(expected['out_of_contract'])} out of contract"
            )
            return 0
        return 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CASES_PATH.write_text(cases_text)
    EXPECTED_PATH.write_text(expected_text)
    print(
        f"wrote {len(cases['cases'])} cases "
        f"({len(expected['cases'])} reference-backed, "
        f"{len(expected['unsupported'])} oracle gaps, "
        f"{len(expected['out_of_contract'])} out of contract) to {OUT_DIR}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
