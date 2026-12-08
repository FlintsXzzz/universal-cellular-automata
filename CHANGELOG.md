# Changelog

All notable changes. Format loosely follows Keep a Changelog; versions are
pre-1.0 and the semantics contract is versioned separately (`SEMANTICS.md` v1.0).

## [0.1.0]: initial implementation

### Added: contract

- `docs/SEMANTICS.md` v1.0: normative cross-language semantics. Grid layout and
  indexing, lexicographic neighbour-offset ordering, the four boundary index
  mappings, the three update orders, exact formulas for all 13 rule families, the
  mulberry32 PRNG, statistics, and serialization.
- `shared/schemas/model.schema.json` (JSON Schema 2020-12) with cross-field
  constraints and closed enums.
- Documented non-equivalences: continuous models agree to `1e-6`; `sequential` and
  `random` are not comparable to `synchronous`.

### Added: model and pattern libraries

- 20 models across classical, elementary, complex and scientific categories, each
  with a literature reference.
- 9 patterns (block, blinker, toad, beacon, glider, LWSS, r-pentomino, pulsar,
  Gosper glider gun), each verified by cell count and by observed behaviour.

### Added: Python engine (`python/uca_engine`)

- `Mulberry32` PRNG with exact 32-bit wrapping; seed 0 valid.
- `GridSpec` with padded strided accumulation for the synchronous path.
- 13 rule classes, each exposing a vectorised `step_sync()` and a scalar
  `cell_value()` for immediate-visibility updates.
- Expression rule: tokenizer, recursive-descent parser, NumPy evaluator; division
  by zero is defined as 0.
- `Simulation`: initialize, reset, clear, randomize, step, step_back (64-frame
  history), run, statistics, dict/file IO.
- Visualisation: deterministic golden-angle state palette, code-computed viridis
  LUT, `state`/`heatmap`/`density` render modes, PNG and animated GIF export.
- Experiments: parameter sweeps over seeds by dotted path, CSV and JSON export.
- Analysis: periodicity detection, still-life detection, population/entropy series.
- `uca` CLI: `list`, `run`, `validate`, `experiment`, `patterns`, `init`;
  structured errors, exit codes 0/1/2.
- `pyproject.toml` (PEP 621) with `viz` extra and the `uca` console script.

### Added: conformance harness

- `scripts/reference_impl.py`: naive per-cell implementation sharing no code with
  the engine, used as the fixture oracle.
- `scripts/gen_fixtures.py`: 38 fixtures covering every model plus boundary,
  update-order and initialisation variants.
- Python suite: 191 tests covering fixtures, semantics, boundaries, elementary bit tables,
  generations decay, entropy, initialisation parity, pattern behaviour, expression
  equivalence with built-in rules, validation, CLI, visualisation, experiments,
  analysis.

### Added: TypeScript engine and studio (`web`)

- Engine: identical PRNG, boundary mapping, 13 rules with both update paths,
  expression evaluator, spec validation, simulation, statistics.
- Web suite: 64 tests, including replay of every shared fixture (int32 exact,
  float32 ≤1e-6) and a guard that the web copies of the model/pattern libraries stay
  byte-identical to `shared/`.
- Studio: Canvas 2D renderer with zoom/pan/cell editing, transport bar, model
  picker, rule editor, statistics panel, pattern library, in-browser experiment
  panel, import/export, keyboard shortcuts, mobile-first layout.

### Fixed

- **Reference implementation returned `None` for every neighbour** under the `dead`
  boundary, which made every fixture all-zero. The oracle was wrong, not the engine.
- **Reference implementation built 2D shapes incorrectly**, raising `IndexError`.
- **PRNG state offset in `Simulation.__init__`**: eager initialisation consumed draws
  before the first step, so stochastic models diverged from the reference at
  generation 1. Fixed with `initialize=False`; generation 0 is now defined as the
  seeded PRNG state.
- **`beacon.json` was not a beacon.** It contained two complete 2×2 blocks, a still
  life. Corrected to the 6-cell beacon matching the LifeWiki oscillator.
- **Unknown rule types were accepted at validation** and only failed at step time.
  Now rejected with `unknown_rule_type`, with a test asserting the validator's type
  set equals the rule registry.
- **Expression division by zero emitted uninitialised memory** (`np.divide` without
  `out=`), producing a NumPy warning and garbage in masked slots. Now allocates a
  zero-filled output, so `x/0` is deterministically 0.
- **3D coordinate bindings collapsed `y` and `z` onto the first axis** in the
  expression rule, in both engines and on both update paths. Only reproducible in
  3D, which no fixture covered. Fixed with an explicit `x`=last, `y`=middle,
  `z`=first mapping, regression-tested in Python *and* TypeScript, and written into
  `SEMANTICS.md` §5.11 as a normative statement.
- **`uca_engine.models` raised `KeyError` on import.** The module generated a class
  named `Highlife` from the id `highlife` but then hardcoded an alias for
  `HighLife`. Nothing imported the package: the tests and the CLI both went through
  `core.spec`, so a broken module sat in the middle of the public API with a green
  suite. Class naming now uses an explicit override table, the loop temporaries are
  deleted instead of leaking as phantom exports (`_cls` was itself a class), and
  `tests/test_models_module.py` imports the package and instantiates every exposed
  class.
- **`Simulation(model=GameOfLife())` did not work.** This form is the one the README
  and the package docstring advertise, but `validate_model` only accepted a dict and
  raised `bad_model`. It now accepts any object with `to_dict()`, which is what the
  model-reference classes provide.
- **1D constant coordinate returned a scalar** from the vectorised expression path,
  collapsing the whole grid to a 0-d array. Constant axes are now broadcast arrays.
- **TypeScript `random_states` initialization consumed an extra grid of PRNG draws**
  when `density` was 1, while Python drew none. Both engines produce the same
  generation-0 grid, so no fixture caught it, because they would have diverged at
  the first stochastic step. Fixed by skipping the mask pass entirely at `density == 1`,
  and added `shared/fixtures/rng_consumption.json` (7 cases) plus matching Python
  and TypeScript suites that pin draw *consumption*, not just sequence equality.

### Changed

- `lenia.json` was named "Lenia (Orbium)" and claimed to reproduce the Orbium
  lifeform. It uses a Gaussian ring kernel, which is a documented Lenia variant but
  not Chan's original bump function, and noise initialisation does not produce
  Orbium. Renamed and re-described to state exactly what it is.
- `SEMANTICS.md` §4 no longer lists `asynchronous_random_subset` as supported: it is
  reserved and unimplemented, and both engines reject it.
- Validation now reports precise codes `unknown_boundary`, `unknown_update` and
  `unknown_rule_type` instead of folding them into `bad_model`/`bad_rule`. The
  documented labels now match what the CLI actually prints. Both engines and both
  test suites were updated together.

### Known gaps at this version

- Studio UI integrated against the engine; full interaction verification is recorded
  in `DELIVERY_REPORT.md`.
- Web Worker offload, sparse grids, WebGL rendering and 3D slice navigation are
  designed but not implemented, and are labelled as such everywhere.
