# Project Specification

## 1. Purpose

A general cellular-automata platform where the *model* is data, not code. The same
JSON model definition must produce the same evolution in a browser studio and in a
Python scientific engine.

The scope is deliberately wider than the classical binary 2D grid: arbitrary
dimensions (1D/2D/3D), arbitrary state counts, arbitrary neighbourhoods, four
boundary conditions, three update orders, discrete and continuous cell values.

## 2. The two deliverables

### A. Web Simulation Studio
TypeScript + React + Vite, Canvas 2D renderer, mobile-first. Interactive editing,
live statistics, pattern library, experiment panel, import/export.

### B. Python Scientific Engine
`uca_engine` package on NumPy. Batch experiments, statistical export, image/GIF
rendering, periodicity analysis, CLI.

### C. Shared contract
`docs/SEMANTICS.md` (normative), `shared/schemas/model.schema.json`,
`shared/models/` (20 models), `shared/patterns/` (9 patterns), `shared/fixtures/`
(38 conformance fixtures).

## 3. Model format

```json
{
  "id": "game_of_life",
  "name": "Conway's Game of Life",
  "category": "classical",
  "dimensions": 2,
  "states": 2,
  "neighborhood": { "type": "moore", "radius": 1 },
  "boundary": "dead",
  "background": 0,
  "update": "synchronous",
  "rule": { "type": "life", "birth": [3], "survival": [2, 3] },
  "initialization": { "type": "random", "density": 0.3 },
  "parameters": {},
  "defaultSize": { "width": 120, "height": 80 },
  "reference": "Gardner, Scientific American 223(4), 1970"
}
```

Required: `id`, `name`, `dimensions`, `states`, `neighborhood`, `boundary`,
`update`, `rule`. Everything else has a documented default. Cross-field constraints
are enforced at validation: `life` requires 2 states, `elementary` requires 1
dimension and 2 states and exactly 2 offsets, `generations` requires ≥3 states.

`parameters` holds per-model knobs (growth rates, thresholds, Lenia constants) so
that an experiment can sweep them by dotted path without editing the model.

## 4. Feature matrix: implemented and verified

| Capability | Python | TypeScript | Evidence |
| --- | --- | --- | --- |
| 1D / 2D / 3D grids | yes | yes | `test_semantics.py`, fixtures |
| int32 discrete + float32 continuous | yes | yes | fixtures with `dtype` |
| Moore / von Neumann / custom offsets | yes | yes | offset lists asserted exactly |
| periodic / dead / reflective / clamp | yes | yes | 4 boundary fixtures differ correctly |
| synchronous / sequential / random update | yes | yes | update fixtures, seed reproducibility |
| 13 rule types | yes | yes | per-type fixtures + unit tests |
| 8 initialisation types | yes | yes | `initialization.json` fixture set |
| Seeded PRNG (Mulberry32) | yes | yes | RNG parity test |
| Step back (64-frame history) | yes | yes | `test_semantics.py` |
| Statistics (population, counts, density, entropy) | yes | yes | entropy asserted 0 / 1 bit |
| Model library (20 models) | yes | yes | every model has a fixture |
| Pattern library (9 patterns) | yes | yes | behavioural oscillator tests |
| PNG / GIF export | yes | n/a | real files written |
| CSV / JSON experiment export | yes | n/a | real files written |
| Parameter sweeps over seeds | yes | n/a | sweep count asserted |
| Periodicity detection | yes | n/a | blinker 2, pulsar 3, block 1 |
| CLI | yes | n/a | 6 subcommands |
| JSON Schema validation | yes | yes | malformed input rejected, no crash |

A dash means "not implemented", not "planned and done".

## 5. Quality gates

These are the gates the project is judged by. Each one has an automated check.

1. **Mathematical correctness.** Rules match their published definitions, verified
   against literature cases: Rule 30's triangle, Rule 110, Rule 184 traffic flow,
   blinker/glider/toad/beacon/pulsar/Gosper gun periods.
2. **Cross-platform equivalence.** Both engines replay every fixture exactly.
3. **No invented mathematics.** Every library model cites a source; none imitates
   a named model with made-up rules. Where a model is a *simplified* member of a
   family (e.g. the stochastic forest-fire and vegetation models), the description
   says so instead of borrowing the prestige of a famous name.
4. **No silent failure.** Malformed models, bad JSON, unknown types and
   out-of-range values produce structured errors with codes and paths.
5. **No fake output.** Every statistic, image and CSV is produced by a real run.
6. **No unshipped feature presented as shipped.** See the matrix above and the
   "designed but not shipped" section of `ARCHITECTURE.md`.
7. **Mobile usable.** The studio is laid out for a 1024×600 tablet in both
   orientations with touch targets ≥44 px.

## 6. Non-goals

- Not a distributed/cloud simulation service.
- Not a GPU renderer or a physics engine.
- Not a proof assistant: "equivalent" means "agrees with the fixtures", with the
  float tolerance stated (1e-6) and the known non-equivalences listed.
- Not a package registry for third-party rules beyond the `expression` grammar and
  the registry pattern.

## 7. Known limitations (honest)

- Continuous (Lenia-style) models agree only to 1e-6, not exactly, because float32
  accumulation order differs between NumPy and JavaScript.
- `sequential` and `random` updates are not comparable to `synchronous` by design;
  they are compared only within the same update mode.
- The stochastic rules consume PRNG draws in a fixed documented order. Changing that
  order changes results, so it is part of the contract, not an implementation detail.
- The Lenia model uses a Gaussian ring kernel, which is a documented variant; it is
  not Chan's original bump function and the model description says so.
- 3D grids are supported by both engines but the web studio renders 2D slices only.
- Grid size is capped at 2^24 cells to keep a single typed array under control.
