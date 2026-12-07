---
description: Add a new rule type across the contract and all three engines
---

New rule type: $ARGUMENTS

First, check whether the `expression` rule can already do it. If so, propose that.

Phase 1, then STOP for my approval: draft the `docs/SEMANTICS.md` section with the exact
formula, parameters and defaults, state/dimension constraints, tie-breaks, PRNG draws,
and behaviour under all three update modes.

Phase 2, after approval:
1. `scripts/reference_impl.py`, written from the SEMANTICS text before the engines
2. `python/uca_engine/rules/__init__.py` (class with both paths, `REGISTRY`) and
   `core/spec.py` (`KNOWN_RULE_TYPES`, validation)
3. `web/src/simulation/types.ts`, `rules.ts` (class with both paths, `buildRule`),
   `spec.ts` (`KNOWN_RULE_TYPES`, validation)
4. `web/src/components/RuleEditor.tsx` controls
5. `shared/schemas/model.schema.json` if there are cross-field constraints
6. Tests in both engines and cases in `scripts/parity_cases.py`; regenerate
7. `scripts/verify.sh`, then the parity-reviewer subagent on the diff
