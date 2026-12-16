# UCA Engine — Verified Baseline (v0.1.0)

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Research date:** 2026-12-01  
**Repository inspected:** `/home/hype/projects/universal-cellular-automata`  
**Git state observed:** branch `master`, no commits yet; all repository files are untracked. No application source code was modified.  
**Verification run:** `scripts/verify.sh` — **passed**: Python 201 tests; every shared model valid; all 9 pattern files parse and match metadata; fixtures regenerate byte-identical; TypeScript typecheck; Vitest 93 tests across 11 files; Vite production build; final `all gates green`, `passed: 7 failed: 0`. The repository itself reports package version `uca-engine` `1.0.0` and web `0.0.0` in package metadata; CHANGELOG says `v0.1.0`.  
**Host verified:** `Linux 6.18.58.1-microsoft-standard-WSL2 x86_64`; `node v24.21.0`; `Python 3.14.4`. Docs (`docs/TECH_STACK.md`) also record Python 3.14.4, pip 25.1.1, uv 0.13.1, NumPy 2.5.5, Node 24.21.0, npm 11.19, React 18.3.1, Vite 5.4.x, TypeScript 5.6.x; printed verify used Vite 5.4.21 / Vitest 2.1.9. ARM64 not tested. Repo venv `python/.venv` is uv-created and has no `pip` inside; use `uv pip install --python .venv/bin/python ...` or a fresh venv. CLI verified as `.venv/bin/python -m uca_engine.cli`; `uca` script exists only after editable install.

## Status vocabulary

- **Implemented and verified** — source inspected and exercised by tests/fixtures or `scripts/verify.sh` in this pass.  
- **Implemented but insufficiently tested** — source exists; tests are partial, cross-engine parity is limited, or behavior is not independently re-measured.  
- **Partially implemented** — core path exists with documented gaps.  
- **Planned** — roadmap/docs only; not in engine.  
- **Not implemented** — absent.  
- **Unknown** — could not verify from source/docs in this pass.

## What UCA Engine is

**Model is data, not code.** One strict JSON model (`docs/SEMANTICS.md`, v1.0) defines grid, states, neighborhood, boundary, update order, rule type + parameters, numeric `dtype`, background, initialization. Two independently written engines implement the same contract: **Python 3.10+ / NumPy** (`python/uca_engine`) and **TypeScript typed-arrays** (`web/src/simulation`). A third naive reference `scripts/reference_impl.py` (no `uca_engine` imports) generates shared fixtures. Shared JSON schemas/models/patterns/fixtures are reused; the web keeps synchronized copies. Cross-platform agreement is the primary correctness gate. No plugin package registry, no code execution from model files, no generated-code engine.

Primary language stack: **Python + NumPy**; **TypeScript + React 18 + Vite 5**; JSON Schema **2020-12** contracts. CLI `uca`. No database, server, Docker, GPU, or SciPy/Numba/Cython/CUDA/WebGPU/WebGL/Web Worker execution.

## Capability profile

| Dimension | What exists | Status |
|---|---|---|
| Languages | Python 3.10+ package `uca-engine` 1.0.0, `uca` console; TypeScript strict web app; JSON schemas; no native C/Rust extension. | Implemented and verified |
| Simulation / CA families | 13 rule types (below); arbitrary dimensions 1/2/3; arbitrary state counts int32/float32; custom neighborhoods; 4 boundaries; 3 update orders; discrete + continuous cells; stochastic rules with contract PRNG; reversible history (not reversible CA algebra); expression rules. | Implemented and verified; parity strongest for `synchronous`. `sequential`/`random` have same-mode tests only; cross-engine parity not fully verified. |
| Dimensions | `dimensions` 1/2/3. Shape: 1D `[width]`; 2D `[height,width]`; 3D `[depth,height,width]` (Python/TS internal order). CLI `--shape` `WxH`/`DxHxW`. Dense grid only. Studio renders 2D slice of 3D. | Implemented and verified for engine; 3D studio limited. No 4D+. |
| Rules | Strict cross-field validation + registry `build_rule`. 13 types; every rule implements dual `step_sync` + `cell_value` (Python) / `stepSync` + `cellValue` (TS) for immediate visibility in `sequential`/`random`. Unknown rule types rejected. | Implemented and verified. No user plugin hook beyond `expression`; no external rule packages. |
| State / grid | `int32` discrete (states 2..65536) or `float32` continuous. Dense typed arrays; Python NumPy `int32`/`float32`, TS `Int32Array`/`Float32Array`. Max cells `2^24`; max neighborhood offsets 4096; max states 65536. Background for `dead`. No sparse, no infinite grid, no bit-packing, no GPU textures. | Implemented and verified. |
| Determinism | Mulberry32 exact 32-bit cross-language PRNG; seed default 0; no OS randomness; documented draw order and consumption; offset ordering lexicographic; boundary mappings exact; update order normative; shared RNG fixtures. Synchronous int32 byte-exact; float32 tolerance 1e-6 due accumulation order. `sequential`/`random` not compared to `synchronous`. `step_back` restores grid/generation, not PRNG. | Implemented and verified for synchronous; implemented but insufficiently tested for cross-engine `sequential`/`random`. Known implementation differences below. |
| Numerical behavior | int32 exact; float32 continuous; expression division by zero yields 0; Lenia Gaussian/clamp; no arbitrary precision; no JAX/X64; PRNG integer arithmetic exact. | Implemented and verified; float accumulation order can differ. |
| Execution | Single-threaded; `synchronous`, `sequential`, `random`. Python synchronous vectorized NumPy padded strided accumulation; scalar cellwise path padded in-place. TS synchronous per-cell original-grid reads + boundary resolve; TS cellwise cloned `work` in-place. Python step copies history. No async engine, no worker pool, no multiprocessing, no distributed, no GPU. `web/src/workers/` exists but is empty; Web Worker offload is **designed/planned, not implemented**. | `synchronous` implemented and verified. `sequential`/`random` implemented; exact parity caveats below. Async not implemented. |
| History / time travel | `step_back`, snapshot history (`history_limit`, **default 64**, configurable; no hard cap in source), snapshots copied before each step, `Simulation.run`, Python `to_dict`/`from_dict`, `save`/`load`, TS `toDict`/`fromDict`. No delta encoding, no branching UI, no checkpoint manager, no replay export. `step_back` does not rewind PRNG. | Implemented and verified; PRNG-rewind semantics documented. No robust persistent replay format. |
| Serialization / interchange | Strict JSON model; JSON Schema 2020-12 `shared/schemas/model.schema.json`, `initialization.json`, per-model schemas; shared models/patterns; generated fixtures; CLI import/export; web Import/Export. Python `to_dict`/`from_dict`; TS `toDict`/`fromDict`. No general state-level standard (RLE/Life 1.05/Run Length Encoded/MCL), no CSV/HDF5/NetCDF, no snapshot format beyond grid JSON. Pattern JSON own schema-ish metadata; 9 Life patterns. | Implemented and verified for model + fixtures. Pattern interchange limited; no external CA format interoperability. |
| Rendering | Web Canvas 2D; `renderGrid` single `putImageData`; typed `Uint32Array`; palette modes; optional hairline gridlines; selection/hover; `devicePixelRatio`; `requestAnimationFrame`; simulation rate independent of frame rate; 2D slice for 3D; 1D rendered one row; no per-cell `fillRect`. Python `visualization` palette/PNG/GIF/heatmap; **matplotlib optional `[viz]`**, not engine core. | Canvas implemented and verified by build/tests; rendering not separately benchmarked in this pass. Python PNG/GIF requires matplotlib. No WebGL/WebGPU/OffscreenCanvas/worker rendering. |
| UX / editing | React studio: canvas zoom/pan/cell editing; transport; model picker; rule editor; live stats; pattern library; in-browser parameter sweeps; import/export; keyboard shortcuts; mobile-first; inspector; experiment panel. Pattern placement verified. `RuleEditor`, `ExperimentPanel`, etc. | Implemented; UI responsiveness not measured; design not part of engine. 3D editing limited. |
| Testing | Python `pytest` 201 passed; Vitest 93 passed; shared fixture conformance 31 + rng/expression/etc.; 3-way reference agreement; byte-identical fixture regen; typecheck; production build; `scripts/verify.sh` full gate. No E2E browser suite in `verify.sh`; `web/verify.cjs` ad-hoc headless-Chrome smoke not part of npm test/verify; no CI in repo; no perf regression gate; no formal coverage report. | Implemented and verified; E2E/CI not implemented. |
| Performance | Single-threaded dense; no GPU. Synchronous vectorized Python reported ~39–66M cell updates/s on build host; repo bench table e.g. Life 120x80 0.65ms/14.7M; Life 1000x1000 25.5ms/39.2M; Lenia 100x100 10.6ms/0.94M; sequential Life 120x80 194ms vs 0.65ms (~300x); `scripts/bench.py` 3 warmup + timed mean. **Not independently re-measured in this research pass.** History memory scales with `history_limit` (default 64) × cells × bytes. | Implemented; repository-reported performance, methodology identified; no cross-browser/GPU evidence. |
| Interoperability | JSON contract shared Python/TS/reference; Python API `Simulation(model, shape, seed, history_limit, initialize)`; TS mirrors; CLI; fixtures. No package publishing proof in this pass; no Rust/WASM ABI; no DB; no external pattern library beyond bundled. | Implemented and verified source; package registry status unknown. |
| Extensibility | Contract-first; 13 registry rules; dual sync/cellwise; strict validation; shared JSON. No runtime plugin loading; no custom neighborhood loader beyond `custom` offsets; no JS/Python rule hooks; no sandbox; expression language only. No distributed plugin system. | Partially implemented (data extensibility only). |
| Documentation | `docs/SEMANTICS.md` normative v1.0; `ARCHITECTURE.md`, `PROJECT_SPEC.md`, `TECH_STACK.md`, `PERFORMANCE.md`, `ROADMAP.md`, `AUDIT_REPORT.md`, `DELIVERY_REPORT.md`, guides; README honest limitations; CHANGELOG. No `AGENTS.md` inside repo originally; external system now supplies repo-specific AGENTS. No CI. | Implemented; high quality for contract; external research not part of baseline. |

## Rule system (13 types, verified registry)

All types require `id`, `name`, `dimensions`, `states`, `neighborhood`, `boundary`, `update`, `rule`. `rule.type`:

1. **life** — Conway-style; `birth` default `[3]`, `survival` default `[2,3]`; states must be 2.  
2. **generations** — life-like + dying states; `birth` `[2]`, `survival` `[]` defaults; `dying=states-1`; counts live (state==1), not dying; states≥3.  
3. **elementary** — 1D; `code` 0..255; bits order left/center/right normative; states 2; two offsets `[-1,0,1]`.  
4. **totalistic** — `table` required; `include_center` false default; counts states==1; clip; optional `target`.  
5. **cyclic** — `threshold` 1 default; if any neighbor `(self+1)%states` count ≥ threshold advance; includes self in `n` per docs but cyclic counts non-self successor.  
6. **majority** — strict majority of full neighborhood incl. self; tie unchanged.  
7. **immigration** — Life-like + color; states 3; `color` 2 default; birth inherits majority neighbor color 1 vs 2.  
8. **stochastic_fire** — states 3 (empty/tree/fire); `growth` 0.01; `lightning` 0.0005; fire→empty; draw order two full-grid arrays `r1` lightning on trees then `r2` growth on empty; empty cannot ignite.  
9. **excitable** — states≥3; `threshold` 2; resting→excited if resting neighbors (state1, excludes self) ≥ threshold; excited→recovering; recovering→resting.  
10. **epidemic** — states 3 (S/I/R-like); `beta` 0.3; `gamma` 0.1; `p=1-(1-beta)^k`; draw order `r1` recovery infected then `r2` infection susceptible.  
11. **vegetation** — states 2; `growth` 0.02; `mortality` 0.005; `spread` 0.05; draw order `r1` mortality vegetated, `r2` growth empty, `r3` spread empty if occupied neighbor.  
12. **continuous** — Lenia-style; float32 synchronous only; `radius` 13; `mu` 0.15; `sigma` 0.017; `dt` 0.1; Gaussian ring kernel `exp(-0.5*x^2)`, `x=(r-R)/(R/2)`; `g=2*exp(-0.5*((u-mu)/sigma)^2)-1`; `clip(new,0,1)`. Python padded boundary; TS skips null boundary neighbors (known divergence; `dead`+`continuous` parity not guaranteed). `sequential`/`random` not contract for continuous; TS still has cellwise path but not parity-tested.  
13. **expression** — safe custom expression; restricted tokenizer + recursive-descent; no `eval`; bindings `s,n,t,x,y,z,g`, function `r()`, constants `pi`, `e`; funcs `if`, `min`, `max`, `floor`, `abs`; operators `and`, `or`, `not`; arithmetic `%`, comparisons. `n` = number of neighbours equal to 1 (both discrete and continuous paths); `t` = sum of neighbour states; `g` = generation index; `r()` = uniform PRNG draw. Output `floor(v+0.5)` clipped to states for int32; continuous clip 0..1. Unknown functions/vars rejected or fail at runtime depending engine; division by zero → 0. **Python/TypeScript parity for all expression corners is implemented but insufficiently tested; `pi`/`e` handling was checked and is present in both.**

## Boundary conditions (exact)

- `periodic` — wrap/torus; Python `((p % n)+n)%n`; TS floored modulo.  
- `dead` — outside = `background` (default 0; float allowed for continuous); NumPy `constant`.  
- `reflective` — `p<0 → -p-1`; `p≥n → 2n-p-1`; NumPy `symmetric`; TS `while` fold. Python `reflective` for `n==1`.  
- `clamp` — `min(max(p,0),n-1)`; NumPy `edge`.  
Unknown boundary rejected. `background` only used for `dead`. Padding width = max |offset| per axis. Neighbor ordering for accumulation lexicographic offset order; `custom` offsets sorted unique, zero excluded.

## Update orders (exact)

- `synchronous` — read previous grid, write new; random draws before commit in documented order.  
- `sequential` — row-major/lexicographic cell order, no order list; immediate visibility; `None` order.  
- `random` — Mulberry32 Fisher–Yates permutation descending `j=floor(random*(i+1))`; immediate visibility.  
**Known caveat:** Python sequential/random updates a padded array in place; does it update padding for neighbor reads? Source inspection shows padding initialized once and current cell updated; boundary padding is not re-padded for every neighbor read. TS reads `work` with boundary resolve after mutations. Therefore cross-engine `sequential`/`random`, especially periodic/reflective boundary cells, is **implemented but insufficiently tested**. Docs explicitly say `sequential`/`random` compared only within same mode. `reserved asynchronous_random_subset` rejected.

## PRNG (Mulberry32, normative)

32-bit state; seed `&0xffffffff`; `a += 0x6d2b79f5` with wrapping; `t = imul(a ^ (a>>>15), 1|a)`; `t = (t + imul(t ^ (t>>>7), 61|t)) ^ t`; output `(t ^ (t>>>14))>>>0`; `random = output / 4294967296`. Python uses uint32 masking; TS uses `Math.imul` and `>>>0`. Seed 0. No `crypto`. Draw order is contract; see `docs/SEMANTICS.md`, `shared/fixtures/rng_consumption.json`, `gen_rng_fixtures.py`, Python/TS RNG tests. PRNG is not reset by `step_back`, `clear`, or `reset`; `randomize` consumes draws from the current PRNG state and does **not** reset it.

## Grid representation

`Grid` dense contiguous row-major; int32 or float32; `flat[index]`. Offsets integer tuples; zero excluded; moore/von_neumann/custom. No sparse, no chunks, no tiling, no bit-packed, no Hilbert ordering, no GPU buffer, no Web Worker transfer. Cap `2^24` cells. `MAX_OFFSETS=4096`. Pattern placement centered/top-left 2D; 3D pattern placement limited (Python centered 3D only z; no x/y centering; `_apply_pattern` bounds only first two axes; TS patterns only 2D; TS 3D centered sets `[idx,0,0]`). **Implemented but insufficiently tested for 3D patterns.**

## Model contract & validation

Required fields; strict; no silent clamping; structured `{code,message,path}`; hard error; CLI `error[code]`, exit 1, no raw traceback. Codes include `missing_field`, `bad_model`, `unknown_model`, `bad_json`, `bad_dimensions`, `bad_states`, `too_large`, `unknown_rule_type`, `unknown_boundary`, `unknown_update`, `bad_parameter_path`. `id` regex `^[a-z0-9_]+$`, len 2-64; name 1-120; states int 2..65536; dimensions 1..3; default `shape` from `defaultSize`; numeric `dtype` is `int32` or `float32`; `background` is a top-level number (default 0); `initialization`; `parameters`. The JSON Schema sets `additionalProperties:false` at the top level and in `neighborhood` only; it does not set it under `rule`, `initialization`, or `defaultSize`, and the Python runtime validator is not a full JSON Schema evaluation. Shared schema `rule.type` is any string at the schema layer; engine known set is strict. `shared/models` 20 models; `shared/patterns` 9 patterns; `shared/fixtures` generated 38 + RNG + initialization + manifest. Do not hand-edit fixtures; regenerate with `scripts/gen_fixtures.py`.

## Initialization

`empty`, `uniform`/`random` density `.3`, `random_states`, `noise` amp `.5`, `centered`, `pattern`, `from_array`, plus `empty`, `uniform`, `random_states`, `noise`, `centered`, `pattern`, `from_array` variants per `shared/schemas/initialization.json`. 8 initialisation types documented in `PROJECT_SPEC`. **Caveats:** Python `noise` truncates int32 via `astype`; TS rounds; `random_states` draw consumption normative but Python/TS cross-engine noise truncation differs; Python `random_states` uses `n+n` draws when density<1; no shared noise parity fixture verified in this pass. `reset` re-applies initialization; `clear`; `randomize`. Pattern copies bundled/shared JSON.

## Deterministic parity & fixtures

`scripts/reference_impl.py` pure Python no shared code. Fixtures generated from reference; `scripts/verify.sh` regenerates byte-identical. Synchronous int32 byte-exact; float32 `1e-6`. Stats rounding `to_dict` 6 decimals; population float `>0.5`; `density`, `stateCounts`, `entropy`, `durationMs`. Sequential/random scientifically different; PRNG draw order normative; no OS entropy. Python synchronous expression vs TS expression corner parity not fully verified. **Same JSON + same seed + same shape + same engine mode = same evolution for `synchronous`.**

## Python API (verified source)

`Simulation(model: str|dict, shape, seed=0, history_limit=64, initialize=True)`. `step`, `step_back`, `run`, `reset`, `clear`, `randomize`, `to_dict`, `from_dict`, `save`, `load`. `GridSpec`. `build_rule`. `Simulation.stats`. Model str loads shared model name. Python package `uca_engine.core`, `rules`, `neighborhoods`, `models`, `experiments`, `analysis`, `visualization`. CLI `uca list`, `run`, `validate`, `experiment`, `patterns`, `init`. Experiments sweep dotted parameter paths; CSV/JSON; seeds. Analysis periodicity/still-life/population/entropy. `SHARED_MODELS`/`SHARED_SCHEMAS` read repo `shared/`; `_REPO_ROOT=parents[2]`; don't run installed package without editable install. No SciPy. Optional `matplotlib` `[viz]`.

## TypeScript API (verified source)

`web/src/simulation/spec.ts` `validateModel`, `GridSpec`, `Simulation` (`stepSync`, `cellValue`, `step`, `stepBack`, `step_sync`, `step_back`, `reset`, `clear`, `randomize`, `toDict`, `fromDict`, `to_dict`, `from_dict`, `stats`, `run`). `Grid`, `Mulberry32`, `buildRule`, `compileExpression`. Rendering `renderGrid`, `Transform`, palette, `Canvas.tsx`. Experiments. Own copies `web/src/models` + `web/src/patterns` sync-tested. TS strict `noUnusedLocals`/`noUnusedParameters`. No `@types` beyond dev. Vitest node env. No Web Worker.

## Web rendering & UX (verified source)

Canvas 2D `renderGrid`; `sliceDims` 1D `[1,width]`, 2D `[h,w]`, 3D `[shape[1],shape[2]]` slice (comment `z=0`); single `putImageData`; `ImageData` + `Uint32Array`; little-endian `r|g<<8|b<<16|a<<24`; optional gridlines scale>2; hover/selection; `dpr=max(1,floor(devicePixelRatio))`; `transform.scale`; `requestAnimationFrame`. `Canvas.tsx`, `TransportBar`, `RuleEditor`, `ModelPicker`, `PatternLibrary`, `StatisticsPanel`, `Inspector`, `ExperimentPanel`, `ImportExport`. No `OffscreenCanvas`, no Web Worker, no WebGL. Not measured FPS.

## Execution & performance architecture (verified, not new measurement)

- Python synchronous: NumPy `pad`, strided views, `np.add` accumulation; int32; no per-cell Python loop.  
- Python cellwise: scalar `cell_value`, padded in-place, full PRNG order.  
- TS synchronous: per-cell JS, `resolveIndex`, boundary; no SIMD intrinsic; typed arrays.  
- TS cellwise: cloned `work`, mutation, boundary read.  
- No worker; empty `web/src/workers`. No `SharedArrayBuffer`; no cross-origin isolation; no WebAssembly.  
- No chunking, no sparse active set, no incremental rendering beyond rAF redraw; no dirty rectangles.  
- History full snapshots; default `history_limit` 64 (configurable, no source hard cap); memory scales with `history_limit*cells*bytes`.  
- `docs/PERFORMANCE.md` says deliberate non-opts: precomputed neighbor tables, sparse, Web Worker, WebGL; `scripts/bench.py` methodology. **Performance table in `PERFORMANCE.md` is repository claim; not independently verified in this research.**

## What is NOT implemented / only planned

**Not implemented:** Web Worker / OffscreenCanvas / SharedArrayBuffer; WebGL; WebGPU; WebAssembly; GPU/CUDA/OpenCL; SIMD intrinsics; multiprocessing; distributed simulation; sparse/infinite/chunked grids; >3D; bit-packing; async updating; asynchronous random subset; delta snapshots/branching replay; external rule plugins; arbitrary-precision; probabilistic UI beyond stochastic rules; pattern standards (Life 1.05/RLE/MCL); SciPy/Numba/JAX/PyTorch/CuPy; E2E/CI; perf regression.  
**Planned (docs/roadmap, not code):** Web Worker offload; sparse; WebGL; 3D slice improvements; rule authoring UI; scientific/validation improvements; collaborative simulation; rule discovery.  
**Unknown:** package registry publishing; browser matrix beyond build; FPS; ARM64; CI status (no `.github` CI).  

## Verified non-goals

No GPU renderer; no distributed cloud; no physics proof; no registry; cap `2^24`; `docs/PROJECT_SPEC.md`. No application source code modified by this research.

## Source evidence (repository-relative)

- `docs/SEMANTICS.md` v1.0 normative.  
- `docs/ARCHITECTURE.md`, `docs/PROJECT_SPEC.md`, `docs/TECH_STACK.md`, `docs/PERFORMANCE.md`, `docs/ROADMAP.md`, `README.md`, `CHANGELOG.md`.  
- `shared/schemas/model.schema.json`, `initialization.json`, `shared/models/`, `shared/patterns/`, `shared/fixtures/`.  
- Python `python/uca_engine/core/rng.py`, `grid.py`, `spec.py`, `simulation.py`; `rules/__init__.py`, `rules/expression.py`, `rules/*`; `cli.py`, `experiments/`, `analysis/`, `visualization/`, `neighborhoods/`, `models/`.  
- `python/pyproject.toml`.  
- TS `web/src/simulation/{types,rng,grid,rules,expression,spec,simulation,statistics}.ts`; `web/src/rendering/{renderer,viewport,palette}.ts`; `web/src/components/*`; `web/src/workers/` (empty); `web/package.json`, `web/tsconfig.json`, `web/verify.cjs`.  
- `scripts/verify.sh`, `scripts/reference_impl.py`, `scripts/gen_fixtures.py`, `scripts/gen_rng_fixtures.py`, `scripts/bench.py`.  
- Verification output in this pass: `scripts/verify.sh` → `all gates green`, `passed: 7 failed: 0`; Python `201 passed`; Web `93 passed`; fixture `byte-identical after regeneration`; Node `v24.21.0`; Python `3.14.4`; Linux WSL2 `x86_64`.

## Parity update (2026-12-03)

The parity caveats in the sections above are now superseded by executable
evidence in `PARITY_VALIDATION_REPORT.md` and `PARITY_MATRIX.json`:

- 115 configurations executed three ways where possible: 106 `EXACT`,
  9 `TOLERANCE`, 0 `DIVERGENT`, 0 engine errors.
- Python cell-wise padding halos were fixed; the previous "sequential/random
  boundary caveat" is closed for the tested cases.
- Stochastic rules now pre-draw full-grid arrays in both engines, matching the
  reference and `rng_consumption.json` (2n/2n/3n draws).
- Python constant-expression 0-d results now broadcast, closing the
  `expr-constants` crash.
- The continuous boundary hypothesis (Python pads vs TS skips) was tested
  across all four boundaries and did **not** produce a divergence; it remains a
  structural difference, not an observed defect.
- 3D support is real for dense simulation; the earlier 3D failures were harness
  `defaultSize` errors. Rendering is still a `z = 0` slice.

Current test counts: Python `326 passed, 14 skipped`; web `197 passed /
12 files`; `scripts/verify.sh` → `passed: 9 failed: 0`.

Remaining parity limits: 14 expression cases are two-way only, 3D has four
cases, float32 coverage is Lenia only, and initialisation/history/serialization
are outside the parity matrix.
