# Architecture

## The central problem

Two implementations of the same mathematics in two languages, which must agree
cell-for-cell. The interesting engineering is not "write a Life simulator" — it is
making "agree" a *testable* claim rather than a hope.

The architecture is therefore built around one rule: **the contract is written
first, and both engines are written against it, not against each other.**

```
                    docs/SEMANTICS.md          <- normative, versioned
                            |
        +-------------------+-------------------+
        |                                       |
   Python engine                          TypeScript engine
   (NumPy, vectorised)                    (typed arrays, scalar+vector)
        |                                       |
        +----------------> shared/fixtures <----+
                                ^
                                |
                    scripts/reference_impl.py
                    (naive, independent, no shared code)
```

Three implementations, one document. `reference_impl.py` is deliberately stupid:
pure Python, per-cell loops, no vectorisation, no imports from `uca_engine`. It is
slow and obviously correct. Fixtures are generated from it. If the NumPy engine and
the TypeScript engine both match the naive reference, then a shared bug would have
to be present identically in three independently written code paths — which is a
much stronger claim than "the tests pass".

## Layer map — Python

```
uca_engine/
  core/
    rng.py          Mulberry32 — exact 32-bit PRNG, cross-language identical
    grid.py         offsets, boundary padding, strided neighbour accumulation
    spec.py         model validation -> normalised dict (+_offsets), structured errors
    simulation.py   the public Simulation object: init, step, history, stats, IO
  rules/
    __init__.py     13 rule classes; each exposes step_sync() and cell_value()
    expression.py   tokenizer -> recursive-descent parser -> numpy evaluator
  neighborhoods/    neighbourhood expansion (re-exported from core.grid)
  models/           library loader + generated per-model reference classes
  visualization/    palette, frame render, PNG/GIF export
  experiments/      parameter sweeps over seeds, CSV/JSON export
  analysis/         periodicity, still-life detection, series extraction
  cli.py            `uca` command line
```

**The dual-method rule.** Every rule class implements two methods:

- `step_sync(grid)` — vectorised over the whole grid, used for `synchronous` update.
- `cell_value(grid, coord, rng)` — scalar, used for `sequential` and `random`.

This exists because sequential/random updates have *immediate visibility*: cell
`n+1` sees the already-updated value of cell `n`. That cannot be vectorised without
a wavefront dependency analysis, so it runs cell by cell. Having both methods on the
same class keeps the two code paths adjacent, which is where drift would otherwise
appear.

**Neighbour accumulation.** For synchronous steps the grid is padded once according
to the boundary mode (`wrap` for periodic, `constant` for dead, `symmetric` for
reflective, `edge` for clamp), then every offset contributes a shifted strided view
that is summed. One pad, `k` slice-adds, no index arithmetic per cell.

## Layer map — TypeScript

```
web/src/
  simulation/
    types.ts        the contract in types: ModelSpec, Grid, Frame, Statistics
    rng.ts          Mulberry32, identical bit behaviour to Python
    grid.ts         Grid class over Int32Array/Float32Array, boundary resolution
    rules.ts        same 13 rule types, same dual stepSync/cellValue split
    expression.ts   same grammar, same evaluator semantics
    spec.ts         same validation rules, same error codes
    simulation.ts   same public API shape as the Python class
    statistics.ts   population / stateCounts / density / entropy
  rendering/        Canvas 2D renderer, viewport transform, palette
  components/       React panels: controls, statistics, rule editor, experiments
  models/           the shared library, loaded as JSON
```

The TS engine mirrors the Python API surface on purpose. A user who has read one
can read the other, and the tests are structurally parallel.

## Data flow — a synchronous step

```
Simulation.step()
  -> rules.stepSync(grid)
       -> pad grid per boundary
       -> for each offset: accumulate shifted view into count arrays
       -> rule formula over counts -> next grid
  -> push current grid onto history (cap 64)
  -> generation += 1, record lastStepMs
```

Rendering is fully decoupled: the renderer reads `simulation.grid` when it is told
to paint, on its own `requestAnimationFrame` schedule. Simulation rate and frame
rate are independent, so a slow renderer never changes simulation results.

## Boundary conditions

Four modes, each with an exact mapping from an out-of-range index to a source:

| Mode | Out-of-range index `p` in `[0, n)` | Implementation |
| --- | --- | --- |
| `periodic` | `((p % n) + n) % n` | numpy `wrap` pad / explicit floored modulo in TS |
| `dead` | background value | `constant` pad / sentinel in TS |
| `reflective` | `p < 0 -> -p-1`, `p >= n -> 2n-p-1` | `symmetric` pad / repeated fold in TS |
| `clamp` | `min(max(p,0), n-1)` | `edge` pad / clamp in TS |

JavaScript's `%` returns a negative remainder for negative operands, so the TS side
uses the floored form explicitly. This is a real cross-language trap and it is
called out in `SEMANTICS.md` and covered by a fixture (`boundary_periodic`).

## Rule engine extensibility

A rule is a spec object, not a subclass requirement:

```json
{ "type": "life", "birth": [3], "survival": [2, 3] }
```

`build_rule(rule_spec, states)` resolves `type` through a registry dict. Adding a
rule means adding one class and one registry entry. The `expression` rule type goes
further: it interprets a restricted arithmetic/boolean grammar over neighbourhood
counts and coordinates, so a user can define new behaviour without writing code —
and it is verified by reproducing Game of Life from an expression, which is a
non-trivial equivalence test.

Unknown rule types are rejected at **validation** time, not at step time, so a bad
model fails immediately with a structured error instead of silently producing zeros.

## Error model

All user-facing failures are structured: `{code, message, path}`.

| Code | Meaning |
| --- | --- |
| `missing_field` | required key absent (with `path`) |
| `bad_model` / `unknown_model` | library lookup failed |
| `bad_json` | file is not valid JSON |
| `bad_dimensions`, `bad_states`, `too_large` | range violations |
| `unknown_rule_type`, `unknown_boundary`, `unknown_update` | enum violations |
| `bad_parameter_path` | experiment override targets a non-existent path |

The CLI catches these and prints `error[<code>]: <message>` with exit code 1. No
raw traceback for a user error, and no silent fallback to a default.

## History and time travel

The simulation keeps the last 64 grids. `step_back()` pops one. This is what makes
"step back" in the UI real rather than a replay-from-start illusion. Memory cost is
`64 * cells * 4 bytes` — 26 MB at 100k cells, which is the reason the cap exists and
the reason it is configurable.

## What is designed but not shipped

Named here so it is never mistaken for done:

- **Web Worker offload.** The step function is pure and takes a grid, so it can move
  into a worker without changing semantics. Not implemented; the UI runs the engine
  on the main thread.
- **Sparse representation.** All grids are dense. A sparse mode would help very
  sparse Life patterns at large sizes; not implemented.
- **WebGL renderer.** Canvas 2D only.
- **3D rendering.** The engine supports 3D grids; the studio renders 2D slices only.
