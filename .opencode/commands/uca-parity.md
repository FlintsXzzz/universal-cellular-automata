---
description: Investigate and verify cross-platform cellular-automata semantics and fixture parity
---

Investigate cross-platform parity for this scope: $ARGUMENTS

Treat `docs/SEMANTICS.md` as normative. Preserve three independent implementations: Python/NumPy, TypeScript/typed arrays, and the naive reference/oracle. Never solve divergence by making one implementation call another or by editing generated fixture outputs to match a faulty engine.

Workflow:
1. Check Git status and preserve user changes.
2. Trace the affected semantics from the contract through all three implementations, schemas, tests, fixtures, and generator code.
3. Identify exact comparison policy: discrete `int32` must match exactly; continuous `float32` uses the documented `1e-6` tolerance. Respect update-mode comparability rules.
4. Inspect fixture manifests and parity harnesses. Confirm which rules, dimensions, dtypes, boundaries, update modes, initialization paths, and RNG draw-consumption cases are actually covered.
5. If asked to fix a divergence, reproduce it with a minimal case, fix the root cause in every applicable independent implementation, and add regression coverage. Change the contract only when the intended scientific semantics genuinely change.
6. Regenerate fixture files only through the documented generator and only when justified by an intentional contract change. Verify deterministic output.
7. Run focused parity tests, then the broader parity/full verification gates when available. Inspect each script before executing it and report actual results only.
8. Review the final diff and report the first divergent generation/cell/coordinate, root cause, fix, tests, and any remaining uncertainty.

Do not claim parity merely because the Python and TypeScript outputs match each other; include the independent reference when the case is supported by it. Do not commit or push unless explicitly requested.
