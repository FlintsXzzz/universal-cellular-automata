# Model authoring

This guide documents the model JSON format and walks through authoring a new model
from scratch. Every field is taken from `shared/schemas/model.schema.json` and the
validator in `python/uca_engine/core/spec.py` (mirrored in
`web/src/simulation/spec.ts`).

## Required vs optional fields

Required (schema `required`): `id`, `name`, `dimensions`, `states`, `neighborhood`,
`boundary`, `update`, `rule`. Everything else is optional with the defaults shown.

| Field | Type | Required | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | string | yes | — | `^[a-z0-9_]+$`, length 2–64 |
| `name` | string | yes | — | length 1–120 |
| `category` | string | no | — | enum: `classical`, `elementary`, `complex`, `continuous`, `scientific`, `custom` |
| `description` | string | no | — | max 2000 chars |
| `reference` | string | no | — | max 500 chars; cite a source |
| `dimensions` | integer | yes | — | 1, 2 or 3 |
| `states` | integer | yes | — | 2–65536 |
| `dtype` | string | no | `int32` | `int32` (discrete) or `float32` (continuous) |
| `neighborhood` | object | yes | — | `{type, radius?, offsets?}` |
| `boundary` | string | yes | — | `periodic`, `dead`, `reflective`, `clamp` |
| `background` | number | no | 0 | value substituted out-of-bounds for `dead` |
| `update` | string | yes | — | `synchronous`, `sequential`, `random` |
| `rule` | object | yes | — | `{type, ...}`; see rule params below |
| `initialization` | object | no | `{"type": "empty"}` | see `docs/SEMANTICS.md` §6 |
| `parameters` | object | no | `{}` | per-model knobs; sweepable by dotted path |
| `defaultSize` | object | no | — | `{width}` (1D), `{height, width}` (2D), `{depth, height, width}` (3D) |

`neighborhood`:

- `type`: `moore`, `von_neumann`, or `custom`.
- `radius`: integer 1–64 (default 1). Ignored for `custom`.
- `offsets`: array of integer arrays (custom only), max 4096 entries, max 3
  components each. The zero offset is rejected. Offsets are sorted lexicographically
  by the validator.

`defaultSize` values must be positive integers and the resulting cell count must not
exceed 2^24 (16,777,216); otherwise `too_large`.

### Rule parameters (from the engine, not the schema)

The schema only requires `rule.type`. The engine validates the rest:

| Rule type | Extra fields (defaults) | Cross-field constraints |
| --- | --- | --- |
| `life` | `birth` ([3]), `survival` ([2,3]) | `states == 2` |
| `generations` | `birth` ([2]), `survival` ([]) | `states >= 3` |
| `elementary` | `code` (30) | `dimensions == 1`, `states == 2`, exactly 2 offsets |
| `totalistic` | `table` (required), `include_center` (false) | table length ≥ `offsets*(states-1)+1` |
| `cyclic` | `threshold` (1) | `threshold >= 1` |
| `majority` | — | — |
| `immigration` | `birth` ([3]), `survival` ([2,3]) | `states == 3` |
| `stochastic_fire` | `growth` (0.01), `lightning` (0.0005) | `states == 3` |
| `excitable` | `threshold` (2) | `states >= 3` |
| `epidemic` | `beta` (0.3), `gamma` (0.1) | `states == 3` |
| `vegetation` | `growth` (0.02), `mortality` (0.005), `spread` (0.05) | `states == 2` |
| `continuous` | `radius` (13), `mu` (0.15), `sigma` (0.017), `dt` (0.1) | `sigma > 0`, `dtype` should be `float32` |
| `expression` | `source` (required; `expression` also accepted) | parsed at load time |

### Initialization types

See `docs/SEMANTICS.md` §6: `empty`, `random` (`density`), `random_states`
(`density`), `uniform` (`value`), `centered` (`width`, `height`, `value`), `pattern`
(`name`, `x`, `y`, `value`), `noise` (`amplitude`), `from_array` (`data`).

### Error codes raised

| Code | When |
| --- | --- |
| `missing_field` | a required top-level field is absent |
| `bad_model` | type/range violation, unknown rule type (`bad_model` in Python, `bad_rule` in the web engine), cross-field constraint failure |
| `bad_json` | file is not valid JSON |
| `bad_dimensions` | `dimensions` not 1/2/3 |
| `bad_states` | `states` outside 2..65536 |
| `too_large` | cell count exceeds 2^24 |
| `unknown_rule_type` | `rule.type` is not one of the 13 supported rule families |
| `unknown_boundary` / `unknown_update` | `boundary` or `update` is outside the enum |
| `bad_neighborhood` | bad neighborhood type/radius/offsets |
| `bad_shape` | shape axis count or size mismatch |
| `bad_init` | unknown init type or bad init data |
| `bad_rule` | bad rule parameters (web engine; Python uses `bad_model` for type and `bad_rule` for params) |
| `bad_expression` | unparsable expression |
| `bad_parameter_path` | experiment override targets a missing path |
| `missing_shape` | no shape and no `defaultSize` |

The CLI prints `error[<code>]: <message>` and exits 1. See `troubleshooting.md`.

## Worked exercise: author a new model

We will author a B36/S23 "HighLife-like" model, using `game_of_life.json` as the
template (same dimensions, states, neighbourhood, boundary, update, init density and
default size) so the numbers stay consistent with a verified library model.

1. Create `my_highlife.json`:

```json
{
  "id": "my_highlife",
  "name": "My HighLife Clone",
  "category": "custom",
  "description": "A B36/S23 life-like rule, authored following the game_of_life example.",
  "reference": "HighLife (Bell, 1994) - simplified reproduction for authoring exercise.",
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

2. Save the JSON above as `my_highlife.json` in the repo root, then validate it:

```bash
cd python
.venv/bin/uca validate ../my_highlife.json
```

Expected: `OK my_highlife`. (The validator runs even though the file is outside
`shared/models/`.)

3. Run it from Python (the CLI `run` subcommand only resolves library ids, so a
file outside the library is loaded with `load_model_file`):

```python
from uca_engine import Simulation
from uca_engine.core.spec import load_model_file

m = load_model_file("../my_highlife.json")
sim = Simulation(m, shape=(40, 30), seed=2)
sim.run(5)
print(sim.generation, sim.statistics()["population"])   # 5 345
```

4. To make it a CLI-runnable library model, copy the file into `shared/models/` and
re-sync the web copy:

```bash
cp ../my_highlife.json shared/models/my_highlife.json
cp shared/models/my_highlife.json web/src/models/my_highlife.json
cd python && .venv/bin/uca validate shared/models/my_highlife.json
cd python && .venv/bin/uca run my_highlife --shape 40x30 --steps 5 --seed 2
```

`uca list` will now include `my_highlife`.

## Adding a fixture

Fixtures are generated by the naive reference implementation, not by hand:

1. Add a case entry to `shared/fixtures/manifest.json`, e.g.

```json
{ "model": "my_highlife", "case": "random", "path": "my_highlife/random.json" }
```

2. Run the generator:

```bash
python scripts/gen_fixtures.py
```

This regenerates `shared/fixtures/` from `scripts/reference_impl.py`. Both engines
then replay the new fixture in their test suites (Python `test_fixtures.py`,
web `tests/fixtures.test.ts`).

3. Re-sync web copies and run both suites:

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