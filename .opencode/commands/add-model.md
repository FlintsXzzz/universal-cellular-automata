---
description: Add a library model using an existing rule type
---

Add this model: $ARGUMENTS

If it cannot be expressed with an existing rule type, stop and tell me (use /add-rule).
Confirm the rule parameters and literature reference with me if I did not give them.
Never invent a citation.

Touch points:
1. `shared/models/<id>.json` (follow `shared/schemas/model.schema.json`), copied to
   `web/src/models/<id>.json`
2. `web/src/simulation/spec.ts`: import and `loadLibrary`
3. `web/src/components/ModelPicker.tsx`: import and metadata entry
4. `web/tests/spec.test.ts`: expected model count
5. `scripts/gen_fixtures.py` (specs list) and `scripts/parity_cases.py` (model lists),
   then run the generators
6. `python/uca_engine/models/__init__.py` only if the class name is irregular
7. `README.md` library list and model count

Then run `uca_engine.cli validate` on the file and `scripts/verify.sh`. Check that the
generated diffs only add cases; explain any change to an existing one.
