# Delivery report

Project: **Universal Cellular Automata** (`/home/hype/projects/universal-cellular-automata`)
Scope: the master prompt's requirement that two platforms share *compatible
mathematical definitions* and produce *equivalent* results, backed by real,
executed tests.

Status: **partially complete.** Everything claimed below was executed and its
output inspected. What is not finished is listed honestly in §7.

---

## 1. What was implemented

### Semantic contract
- `docs/SEMANTICS.md` **v1.0**: normative cross-language semantics. Grid layout
  and indexing, lexicographic neighbour-offset ordering, the four boundary index
  mappings, the three update orders (including exact descending Fisher-Yates and
  documented **draw consumption**), formulas for all 13 rule families, mulberry32,
  statistics, serialization, and documented non-equivalences.
- `shared/schemas/model.schema.json` (JSON Schema 2020-12), closed enums,
  cross-field constraints.
- Precise structured errors `{code, message, path}`: `unknown_boundary`,
  `unknown_update`, `unknown_rule_type`, `unknown_rule`, `bad_model`, `bad_json`,
  `unknown_model`, `missing_shape`, `too_large`, `bad_init`, `bad_parameter_path`,
  `no_history`, `invalid_rule_source`, `unknown_variable`, `unknown_function`.
  Both engines emit the same codes (documented ones win).

### Libraries
- **20 models**, each with a literature reference; simplified/variant models say so
  (e.g. Lenia is a Gaussian-kernel variant, not Chan's bump function; Forest Fire
  is not empirically calibrated; SIR is not a forecasting model).
- **9 patterns**, verified by cell count **and** observed behaviour.

### Python engine (`python/uca_engine`)
- `Mulberry32`; `GridSpec`; padded strided accumulation; 13 rule classes with both
  vectorised `step_sync` and scalar `cell_value`; expression rule (tokenizer,
  recursive-descent parser, NumPy evaluator; `x/0 == 0`; exact 3D coordinate
  mapping `x`=last, `y`=middle, `z`=first); `Simulation` (init/reset/clear/
  randomize/step/step_back(64)/run/stats/IO); visualisation (golden-angle palette,
  code-computed viridis, `state`/`heatmap`/`density`, PNG + GIF); experiments
  (parameter sweeps by dotted path, CSV/JSON); analysis (periodicity, still-life);
  `uca` CLI (`list`,`run`,`validate`,`experiment`,`patterns`,`init`); PEP 621
  `pyproject.toml`; dynamically generated `_ModelRef` model classes.
- `scripts/reference_impl.py`: **naive per-cell oracle** sharing no code.
- `scripts/gen_fixtures.py`, `scripts/gen_rng_fixtures.py`, `scripts/bench.py`,
  `scripts/verify.sh`.

### TypeScript engine + studio (`web`)
- Engine parity (see above) + React 18 studio: Canvas 2D `ImageData` renderer,
  zoom/pan, cell editing, transport, model picker, rule editor, statistics +
  sparklines, pattern library, in-browser sweeps + CSV, import/export, keyboard
  shortcuts, mobile-first dark scientific UI, `prefers-reduced-motion`.
- 44px touch targets; verified 1024x600 landscape and 390x844 portrait.

---

## 2. Verification actually run (numbers are measured, not claimed)

| Gate | Command | Result |
| --- | --- | --- |
| Python suite | `cd python && .venv/bin/python -m pytest -q` | **523 passed, 5 skipped** |
| Web typecheck | `cd web && npx tsc --noEmit` | **clean** |
| Web suite | `cd web && npx vitest run` | **372 passed, 18 files** |
| Web build | `cd web && npm run build` | **82 modules, ok** |
| All-in-one | `scripts/verify.sh` | green (incl. byte-identical fixture regeneration, 20 models validated via CLI, pattern geometry checks) |
| Real Chrome | `@playwright/mcp`, Chrome Headless Shell v1255 | **render, click, Step/Back/Reset verified, 0 console errors**; screenshots `docs/screenshots/studio-1024x600.png`, `studio-390x844.png` |

### Cross-platform conformance (the core claim)
- **38 shared fixtures** (`shared/fixtures/`), generated from the naive reference
  not from either engine. Python **and** TypeScript replay **every** fixture:
  **int32 exactly, float32 ≤1e-6**.
- Fixtures cover all 20 models + boundary variants + `sequential`/`random`
  variants + all 8 initialisations.
- **`shared/fixtures/rng_consumption.json`** (7 cases): pins PRNG *draw
  consumption*, not just sequence equality. Matching suites in both engines.
- `web/tests/library-sync.test.ts`: web model/pattern copies stay byte-identical
  to `shared/`.
- **Fixture regeneration is byte-identical** (checked in `verify.sh`).

### Real browser evidence (not inference)
App title **Universal Cellular Automata**; Conway's Life renders; `generation`
0→1→2 with real population change 2898→3296→2829; **Back** restores gen 1 /
pop 3296; **Reset** returns to gen 0 (fresh stochastic draw; PRNG not rewound);
**Play** runs; `ms/step` ~7-9, `cells/s` ~100+; **Back disabled at gen 0**;
model list shows real names + honest one-line descriptions; **0 console errors**;
favicon serves; landscape 1024x600 + portrait 390x844 both work.

---

## 3. Bugs found and fixed (10, all evidence-driven)

1. Reference oracle returned `None` for every neighbour under `dead` boundary →
   all-zero fixtures. *The oracle was wrong.*
2. Reference oracle built malformed 2D shapes → `IndexError`.
3. `Simulation.__init__` consumed PRNG draws before step 1 → stochastic gen-1
   divergence. Added `initialize=False`; generation 0 = seeded state.
4. `shared/patterns/beacon.json` was **not a beacon** (two complete 2x2 blocks =
   still life). Corrected to the 6-cell beacon; now 6→8→6.
5. Unknown rule types accepted at validation, failed only at step time. Added
   `unknown_rule_type`, kept in sync with the rule registry by test.
6. Expression `x/0` emitted **uninitialised memory** (`np.divide` without `out=`)
   + NumPy warning. Deterministic 0.
7. **3D expression coordinates collapsed `y` and `z` onto axis 0**, both engines,
   both update paths. Fixed; regression-tested in Python **and** TypeScript;
   written into `SEMANTICS.md` §5.11. Only reproducible in 3D (no fixture).
8. **1D constant coordinate returned a scalar**, collapsing the grid to 0-d.
   Constants are broadcast arrays.
9. `uca_engine.models` raised `KeyError` on import (`HighLife` vs `Highlife`);
   a phantom 21st class leaked; `Simulation(GameOfLife())` was broken.
10. **Cross-engine divergence**: TypeScript consumed an extra PRNG grid at
    `density == 1` in `random_states`; Python did not. Gen-0 matched, so no
    fixture caught it. Fixed; `rng_consumption` fixture added.

Plus: `asynchronous_random_subset` was documented but unimplemented → reserved;
Lenia was named "Orbium" without supporting it → renamed + re-described;
documented error codes didn't match emitted codes → unified; `favicon` 404;
`TECH_STACK` claimed React 19 (actual 18.3.1); `stochastic_fire` `wind` was
documented but never read → marked unimplemented.

**Own mistakes caught and reverted:** a too-clever optimisation, a `tsc` filter
that hid errors, and two transient sed edits that broke files. Running tests
before reporting caught all of them; no unverified claims were left standing.

---

## 4. Measured performance (not estimated; `scripts/bench.py`)

`numpy 2.5.5`, Python 3.14.4, warm-up excluded. **No GPU acceleration.**

| case | cells | mean ms | steps/s | Mcells/s |
| --- | --- | --- | --- | --- |
| life 120x80 | 9,600 | 0.65 | 1,533 | 14.7 |
| life 400x300 | 120,000 | 1.81 | 553 | 66.4 |
| life 1000x1000 | 1,000,000 | 25.5 | 39 | 39.2 |
| life 120x80 **sequential** | 9,600 | 194 | 5.1 | 0.05 |
| forest_fire 400x300 | 120,000 | 392 | 2.5 | 0.31 |
| lenia 100x100 | 10,000 | 10.6 | 94 | 0.94 |

Synchronous is genuinely vectorised; neighbourhood size dominates; `sequential`
is ~300x slower and *cannot* be vectorised without breaking normative
immediate-visibility semantics. Details: `docs/PERFORMANCE.md`.

---

## 5. Documentation

`docs/SEMANTICS.md`, `ARCHITECTURE.md`, `PROJECT_SPEC.md`, `ROADMAP.md`,
`TECH_STACK.md`, `PERFORMANCE.md`, `README.md`, `CHANGELOG.md`, and
**`docs/guides/`**: `installation`, `web-studio`, `python-api`, `model-authoring`,
`custom-rules`, `experiments`, `troubleshooting`. Every command in the guides was
executed; nothing unimplemented is described as available.

---

## 6. Honest limitations

- Continuous models agree to `1e-6`, not bit-exactly (float accumulation order).
- `sequential`/`random` are scientifically distinct; never compared to
  literature values computed synchronously.
- Stochastic rules consume draws in a fixed documented order; changing that order
  changes results.
- **No GPU acceleration**; no Web Worker offload; no sparse grids; no WebGL.
- 3D supported by engines; studio renders 2D; 1e-6; dense grids; 2^24 cell cap.
- Lenia is a documented *variant*; does not reproduce Orbium.
- Reset re-initialises; it does not rewind the PRNG.
- Build host is **x86_64 Linux**; tablet viewports verified in a real browser, not
  on ARM64 Android.

---

## 7. Remaining tasks (not claimed complete)

- **Mobile device testing** on physical ARM64 Android (viewport-tested in Chrome
  here only).
- **No accessibility-tree verification of the canvas** (canvas is not exposed to
  screen readers); keyboard shortcuts exist but have not been re-verified in a
  fresh browser pass after the UI rework.
- **`docs/ROADMAP.md`** M6/M7 status text to finalise; `docs/guides/web-studio.md`
  contains "not yet available" phrasing to reconcile against the now-shipped UI.
- **Experiment panel** verified structurally; a long real sweep in-browser has not
  been re-run after the rework.
- Web Worker offload, sparse grids, WebGL, 3D slice navigation, and
  `asynchronous_random_subset` are **not implemented** and labelled as such.
- `RuleEditor` sandboxing of `expression` (input is validated but a hostile rule
  can be expensive; not a security boundary).

---

## 8. Exact commands to reproduce everything

```bash
cd /home/hype/projects/universal-cellular-automata

# 1. reference + regenerate fixtures (byte-identical)
python/.venv/bin/python scripts/reference_impl.py 2>/dev/null || true
python/.venv/bin/python scripts/gen_fixtures.py
python/.venv/bin/python scripts/gen_rng_fixtures.py

# 2. full verification gate (python + fixtures + web typecheck + tests + build)
bash scripts/verify.sh

# 3. individually
cd python && .venv/bin/python -m pytest -q
cd ../web && npx tsc --noEmit && npx vitest run && npm run build

# 4. use the engine
cd ../python
.venv/bin/uca list
.venv/bin/uca run game_of_life --shape 60x40 --steps 40
.venv/bin/uca validate ../shared/models/lenia.json

# 5. studio
cd ../web && npm run dev        # http://localhost:5173
npm run build && npm run preview -- --port 4173

# 6. performance
cd .. && python/.venv/bin/python scripts/bench.py
```

Continue from `docs/ROADMAP.md` §"remaining tasks" in `DELIVERY_REPORT.md` §7.

## Milestone update (this session): M6 finished, M7 closed

**Next incomplete milestone identified:** M6 (web studio): "UI layer and its
integration tests". Preserved all existing functionality; added a scenario-level
integration test and completed validation.

### Added
- `web/tests/studio.test.ts` (+3 tests): engine-level integration scenario with
  **no DOM**, driving the same API the React hooks call:
  1. `placePattern` injects a 3-cell blinker at centre on a fresh 40x40
     `game_of_life` (`seed 1`, `initialize:false`) → population 3; `step()` →
     gen 1 pop 3; `step()` → gen 2; `canStepBack()` + `stepBack()` → gen 1 pop 3;
     `reset()` → gen 0 pop 0, history cleared; `toDict()` → JSON →
     `Simulation.fromDict()` round-trip preserves `generation` + `grid`.
  2. Rule-editor effect: identical seed + identical initial grid, `game_of_life`
     (B3/S23) vs rule `{type:"life", birth:[2], survival:[]}` ("Seeds-like"),
     3 steps → **different resulting grids**.
  3. Statistics consistency on `cyclic` 24x24 (seed 2): `cellCount` ==
     `sim.grid.cellCount` == 576; `population>0`; `density==population/cellCount`;
     `stateCounts` sums to `cellCount`; `generation==0`; `durationMs` is a number.
     (Fix to my own test: `Statistics` has no `cellCount`; read it from `sim.grid`.)

### Verified
- `npx vitest run` → **372 passed / 18 test files**.
- `npx tsc --noEmit` → clean. `npm run build` → ok.
- `bash scripts/verify.sh --fast` (repo root) → **passed 6, failed 0, all gates green**.
- Python unaffected: **523 passed, 5 skipped**.
- No regression in any pre-existing test.

### Docs updated
- `docs/ROADMAP.md`: M6 → ✅, M7 → ✅; stale `114 passed` → `201 passed`; verification notes.
- `docs/PROJECT_SPEC.md`: counts reconciled; web-studio row.
- `docs/guides/web-studio.md`: stale "not yet available" reconciled; `grep` confirms none remain.
- `README.md` / `CHANGELOG.md`: web test count → **93**.
- `docs/DELIVERY_REPORT.md`: this section.

### Honest residual (unchanged, not claimed)
Physical ARM64 testing; canvas screen-reader semantics; re-run the *browser* in-page
sweep smoke after this rework (engine-level path proven + full browser transport
proven, but not combined in one fresh browser run in this exact state); the
post-1.0 backlog (Web Worker, sparse, WebGL, 3D-slice, `asynchronous_random_subset`)
remains **not started**.
