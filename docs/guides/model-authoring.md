# Model authoring

This guide documents the model JSON format and walks through authoring a new
model. The field list follows `shared/schemas/model.schema.json`; the runtime
rules live in `python/uca_engine/core/spec.py` and its TypeScript mirror
`web/src/simulation/spec.ts`.

## Required and optional fields

Required: `id`, `name`, `dimensions`, `states`, `neighborhood`, `boundary`,
`update`, `rule`. Everything else is optional and uses the default shown.

| Field | Type | Required | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | string | yes | none | `^[a-z0-9_]+$`, length 2 to 64 |
| `name` | string | yes | none | length 1 to 120 |
| `category` | string | no | none | `classical`, `elementary`, `complex`, `continuous`, `scientific` or `custom` |
| `description` | string | no | none | at most 2000 characters |
| `reference` | string | no | none | at most 500 characters; cite a source |
| `dimensions` | integer | yes | none | 1, 2 or 3 |
| `states` | integer | yes | none | 2 to 65536 |
| `dtype` | string | no | `int32` | `int32` (discrete) or `float32` (continuous) |
| `neighborhood` | object | yes | none | `{type, radius?, offsets?}` |
| `boundary` | string | yes | none | `periodic`, `dead`, `reflective` or `clamp` |
| `background` | number | no | 0 | value substituted out of bounds for `dead` |
| `update` | string | yes | none | `synchronous`, `sequential` or `random` |
| `rule` | object | yes | none | `{type, ...}`; see the rule parameters below |
| `initialization` | object | no | `{"type": "empty"}` | see `docs/SEMANTICS.md` §6 |
| `parameters` | object | no | `{}` | per-model knobs, sweepable by dotted path |
| `defaultSize` | object | no | none | `{width}` (1D), `{height, width}` (2D), `{depth, height, width}` (3D) |

`neighborhood`:

- `type`: `moore`, `von_neumann` or `custom`.
- `radius`: integer 1 to 64 (default 1). Ignored for `custom`.
- `offsets`: array of integer arrays (custom only), at most 4096 entries with at
  most 3 components each. The zero offset is rejected. The validator sorts
  offsets lexicographically.

`defaultSize` values must be positive integers, and the resulting cell count must
not exceed 2^24 (16,777,216). A larger grid raises `too_large`.

### Rule parameters

The schema only requires `rule.type`. The engine validates the rest:

| Rule type | Extra fields (defaults) | Cross-field constraints |
| --- | --- | --- |
| `life` | `birth` ([3]), `survival` ([2,3]) | `states == 2` |
| `generations` | `birth` ([2]), `survival` ([]) | `states >= 3` |
| `elementary` | `code` (30) | `dimensions == 1`, `states == 2`, offsets exactly `[-1]` and `[1]` |
| `totalistic` | `table` (required), `include_center` (false) | table length exactly `offsets*(states-1)+1`, plus `states-1` when `include_center` |
| `cyclic` | `threshold` (1) | `threshold >= 1` |
| `majority` | none | none |
| `immigration` | `birth` ([3]), `survival` ([2,3]) | `states == 3` |
| `stochastic_fire` | `growth` (0.01), `lightning` (0.0005) | `states == 3` |
| `excitable` | `threshold` (2) | `states >= 3` |
| `epidemic` | `beta` (0.3), `gamma` (0.1) | `states == 3` |
| `vegetation` | `growth` (0.02), `mortality` (0.005), `spread` (0.05) | `states == 2` |
| `continuous` | `radius` (13), `mu` (0.15), `sigma` (0.017), `dt` (0.1) | `sigma > 0`, `dtype == float32`, `update == synchronous`, neighbourhood covers radius |
| `expression` | `source` (required; `expression` also accepted) | parsed at load time |

### Initialization types

See `docs/SEMANTICS.md` §6: `empty`, `random` (`density`), `random_states`
(`density`), `uniform` (`value`), `centered` (`width`, `height`, `value`; 1D and
2D), `pattern` (`name`, `x`, `y`, `value`; 2D), `noise` (`amplitude`; float32),
`from_array` (`data`).

### Error codes

| Code | When |
| --- | --- |
| `missing_field` | a required top-level field is absent |
| `bad_model` | a type or range violation, or a cross-field constraint failure |
| `bad_json` | the file is not valid JSON |
| `bad_dimensions` | `dimensions` is not 1, 2 or 3 (Python; the web validator reports `bad_model`) |
| `too_large` | the cell count exceeds 2^24 |
| `unknown_rule_type` | `rule.type` is not one of the 13 rule families |
| `unknown_boundary` | `boundary` is outside the enum |
| `unknown_update` | `update` is outside the enum |
| `bad_neighborhood` | bad neighbourhood type, radius or offsets |
| `bad_shape` | shape axis count or size mismatch |
| `bad_default_size` | a `defaultSize` field is not a positive integer |
| `bad_init` | unknown initialization type or bad initialization data |
| `bad_rule` | bad rule parameters |
| `bad_expression` | unparsable expression |
| `bad_state` | grid data outside the state range or the wrong length |
| `bad_background` | non-integral background on an int32 grid |
| `bad_parameter_path` | an experiment override targets a missing path |
| `missing_shape` | no shape and no `defaultSize` |
| `duplicate_model` | two library files share one id |

The CLI prints `error[<code>]: <message>` to stderr and exits 1. See
`troubleshooting.md`.

## Worked exercise: author a new model

We author a B36/S23 HighLife-like model, using `game_of_life.json` as the
template (same dimensions, states, neighbourhood, boundary, update, init density
and default size) so the numbers stay consistent with a verified library model.

1. Create `my_highlife.json`:

```json
{
  "id": "my_highlife",
  "name": "My HighLife Clone",
  "category": "custom",
  "description": "A B36/S23 life-like rule, authored following the game_of_life example.",
  "reference": "HighLife (Bell, 1994), simplified reproduction for this exercise.",
  "dimensions": 2,
  "states": 2,
  "dtype": "int32",
  "neighborhood": { "type": "moore", "radius": 1 },
  "boundary": "dead",
  "background": 0,
  "update": "synchronous",
  "rule": { "type": "life", "birth": [3, 6], "survival": [2, 3] },
  "initialization": { "type": "random", "density": 0.3 },
  "defaultSize": { "width": 120, "height": 80 },
  "parameters": {}
}
```

2. Save the JSON as `my_highlife.json` in the repo root and validate it:

```bash
cd python
.venv/bin/python -m uca_engine.cli validate ../my_highlife.json
```

Expected: `OK my_highlife`. The validator runs even though the file is outside
`shared/models/`.

3. Run it from Python. The CLI `run` subcommand resolves library ids only, so
load a file outside the library with `load_model_file`:

```python
from uca_engine import Simulation
from uca_engine.core.spec import load_model_file

m = load_model_file("../my_highlife.json")
sim = Simulation(m, shape=(40, 30), seed=2)
sim.run(5)
print(sim.generation, sim.statistics()["population"])
```

4. To make it a CLI-runnable library model, copy it into `shared/models/`,
mirror the web copy, and run it:

```bash
cp my_highlife.json shared/models/my_highlife.json
cp shared/models/my_highlife.json web/src/models/my_highlife.json
cd python
.venv/bin/python -m uca_engine.cli validate ../shared/models/my_highlife.json
.venv/bin/python -m uca_engine.cli run my_highlife --shape 40x30 --steps 5 --seed 2
```

`uca list` now includes `my_highlife`.

## Adding a fixture

Fixtures are generated by the naive reference implementation, never written by
hand. `shared/fixtures/manifest.json` is an output, not an input.

1. Add a case to the `specs` list in `scripts/gen_fixtures.py`, in the form
   `(model_id, case_id, shape, generations, seed, builder)`.
2. Regenerate from the repo root:

```bash
python/.venv/bin/python scripts/gen_fixtures.py
```

This rewrites `shared/fixtures/` from `scripts/reference_impl.py`. Both engines
then replay the new fixture in their suites (Python `test_fixtures.py`, web
`tests/fixtures.test.ts`).

3. Re-sync the web copies and run both suites:

```bash
cp shared/models/*.json web/src/models/
cp shared/patterns/*.json web/src/patterns/
cd python && .venv/bin/python -m pytest -q
cd ../web && npm test
```

## See also

- `docs/guides/installation.md`
- `docs/guides/python-api.md`
- `docs/guides/custom-rules.md`
- `docs/SEMANTICS.md` (normative contract)
- `shared/schemas/model.schema.json`
