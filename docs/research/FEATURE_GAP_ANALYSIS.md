# Feature gap analysis — UCA Engine vs relevant projects

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Research date:** 2026-12-01. Source of UCA facts: local source/docs verified in `UCA_ENGINE_BASELINE.md`, `docs/SEMANTICS.md`, `docs/PROJECT_SPEC.md`, `docs/ARCHITECTURE.md`, `docs/PERFORMANCE.md`, `shared/`, `python/`, `web/`, `scripts/verify.sh` run on 2026-12-01 (all gates green; 201 Python + 93 web tests). External facts are linked in `REFERENCES.md`. This analysis separates **implemented and verified**, **implemented but insufficiently tested**, **partial**, **planned**, **not implemented**, and **unknown**. No app source modified. No external feature is treated as UCA-implemented. 

## Legend

- **V:** Implemented and verified locally (source + tests/fixtures/docs + `scripts/verify.sh` passed 2026-12-01; runtime behavior not necessarily benchmarked).
- **T:** Implemented but insufficiently tested locally / not independently verified. 
- **P:** Partially implemented. 
- **PLAN:** Planned/roadmap/designed but not implemented. 
- **N:** Not implemented. 
- **U:** Unknown. 
- **N/A:** Not applicable. 
- External column labels are project-author claims unless marked verified source. Not a recommendation; see `PROJECT_COMPARISON.md` and `LICENSE_AND_SECURITY_REVIEW.md`. 

## 1. UCA feature inventory (no gap claim without evidence)

| Area | UCA status | Verified basis | Notes / insufficient testing |
|---|---|---|---|
| Model-as-data JSON | **V** | `docs/SEMANTICS.md`, `shared/schemas/model.schema.json`, `shared/models/`, `python/uca_engine/core/spec.py`, `web/src/simulation/spec.ts`; `uca validate`. | Strict cross-field validation; `additionalProperties:false` is set at the top level and in `neighborhood` only, not under `rule`, `initialization`, or `defaultSize`. Python validation is not a full JSON Schema evaluation. `uca validate` verified. |
| Same model same evolution Python + TS | **V for synchronous fixtures; P for sequential/random** | `scripts/reference_impl.py`, `scripts/gen_fixtures.py`, `shared/fixtures/` 38 + RNG + init; `scripts/verify.sh` byte-identical; int32 exact; float32 1e-6; 201+93 tests. | Sequential/random compared within same mode only; Python/TS sequential/random may differ in scalar edge cases (documented research findings). Continuous not bit-exact. |
| Naive reference | **V** | `scripts/reference_impl.py` independent no `uca_engine` imports; shared fixtures generated from reference. | Reference is naive not production. |
| Languages | **V** | Python 3.10+ package `uca-engine`, TypeScript strict React web. | Host tested Python3.14.4 Node24.21 npm11.19; Python>=3.10; not ARM64; no other languages. |
| Dimensions 1D/2D/3D | **V for simulation; P for rendering** | `dimensions` 1/2/3; shape validation; 3D offsets; 20 models; 3D web renders 2D slice z=0. | No full 3D renderer; no separate 3D viewer. |
| Arbitrary state count 2..65536 | **V** | `MAX_STATES`, int32; `states` schema. | Large states memory/render palette not benchmarked. |
| Discrete int32 + continuous float32 | **V** | `dtype` schema enum `int32`/`float32` (default `int32`); models; docs. | Continuous 1e-6; no other precision. The schema key is `dtype`, not `cell_type` or `cellType`. |
| Rule abstraction 13 types | **V** | `rule.type`; `build_rule`; `step_sync` + `cell_value`; list below. | No arbitrary user-defined rule type beyond `expression`; no external plugin registry. |
| Life-like B/S | **V** | `life`; `generations`. | Life states2; Generations states>=3. |
| Elementary 1D | **V** | `elementary` code0..255; offsets [-1,0],[0,0],[1,0]. | 1D. |
| Totalistic/outer totalistic | **V** | `totalistic`; `n` counts; `include_center`. | Table notation differences across external projects. |
| Cyclic | **V** | `cyclic`. | states arbitrary. |
| Majority | **V** | `majority`. | strict majority. |
| Immigration | **V** | `immigration`. | states3. |
| Stochastic | **V** | `stochastic_fire`, `epidemic`, `vegetation`, `stochastic expression r()`, `sequential/random`; fixed draws. | PRNG order normative; no stochastic arbitrary expression draw ordering beyond `r`. |
| Excitable / reaction-diffusion style discrete | **V** | `excitable`, `epidemic`, `vegetation`; `excitable` threshold. | Discrete approximations; `continuous` Lenia separate. |
| Continuous | **V** | `continuous` Lenia; `dtype=float32`; Gaussian kernel; `dt`. | `continuous` update synchronous only; not general PDE; not bit-exact; boundary differences Python padded vs TS skip null documented. |
| Expression rule | **V** | restricted grammar; bindings `s,n,t,x,y,z,g` plus function `r()` and constants `pi,e`; funcs `if min max floor abs`; operators `and or not`; Python/TS; no eval. | `n` = count of neighbours equal to 1; `t` = neighbour sum. Not Turing-complete; no arbitrary code; no remote plugin. Some scalar edge parity caveats noted. |
| Boundaries 4 | **V** | `periodic`, `dead`, `reflective`, `clamp`; `background`. | No custom boundary function; no separate infinite. |
| Neighborhoods | **V** | `moore`, `von_neumann`, custom offsets; sorted lexicographic; exclude zero; radius derived; max4096. | `custom` arbitrary set; no named hex; no arbitrary neighborhood generator API; Lenia radius13 generated model; no named radius param separate. |
| Update modes 3 | **V** | `synchronous`, `sequential`, `random`. | `sequential` row-major; `random` Mulberry32 shuffle; `asynchronous_random_subset` reserved/rejected; sequential/random not vectorized. |
| Deterministic PRNG | **V** | Mulberry32 exact; seed0; draw order normative; shared RNG fixtures. | No OS randomness in engine; Python `randomize` uses PRNG. Step back does not restore RNG; no replay API. |
| Synchronous scheduling | **V** | `step`; output staged. | No async scheduling. |
| Asynchronous scheduling | **P** | `sequential`, `random` are asynchronous update semantics not async I/O. | No async I/O; no `asyncio` engine; `asynchronous_random_subset` rejected. |
| History / step back | **V** | `history_limit=64`; `step_back`; snapshots. | No redo; no branch; no persistent history serialization; PRNG not restored; history memory. |
| Serialization | **V** | model JSON schema; shared models/patterns; `to_dict/from_dict`, `save/load`, `toDict/fromDict`, `toJSON`; pattern JSON; fixtures. | No `.mcell`, `.rle`, `.mc`, `.json` Golly pattern exchange unless manually mapped; no `.morph`, no CAX; no compressed serialization. |
| Pattern library | **V** | 9 shared patterns; `uca patterns`; web `PatternLibrary`; pattern sync tests. | No huge external pattern DB; no LifeWiki; no `.rle` import/export; no pattern synthesis. |
| Pattern editing | **V** | web canvas cell editing; `setCell`, `applyPattern`, `clear`, `randomize`; CLI model init. | No polygon/stamp selection details verified; no symmetry tools; no collaborative editing. |
| CLI | **V** | `uca list/run/validate/experiment/patterns/init`; Python module invocation verified. | `uca` script after editable install; no shell completions verified; no cloud. |
| Python API | **V** | `Simulation`, `Grid`, `Spec`, `build_rule`, `Mulberry32`, models, experiments, analysis, visualization. | Package reads `shared/` relative to repo; editable install caveat; no installed standalone data package verified. |
| Web studio | **V** | React; canvas; model picker; rule editor; live stats; transport; pattern library; sweep; import/export; keyboard; mobile. | Not worker; not WebGL; not full accessibility audit; no collaboration. |
| Rendering | **V/P** | Canvas2D `ImageData`; palettes; 2D; 3D slice; `requestAnimationFrame`. | No WebGL/WebGPU; no OffscreenCanvas; no worker; no full 3D; no high-DPI audit. |
| Worker | **PLAN/N** | `web/src/workers/` empty; docs designed. | No protocol; no SAB; no cancellation. |
| Performance | **V + UCA-local measurement** | `scripts/bench.py`, `docs/PERFORMANCE.md`, `scripts/verify.sh`. | Only UCA table on Linux x86_64 Py3.14 NumPy2.5.5; no UCA GPU; no sparse; no worker; no external independent UCA benchmark. |
| Experiments | **V** | `uca experiment`; Python `experiments`; web `ExperimentPanel`; sweeps; seeds; dotted parameter paths; CSV/JSON. | No full distributed scheduler; no resume; no statistical significance tests; no parameter optimization; no nested sweeps verified; no automated rule discovery. |
| Analysis | **V/P** | population density state counts entropy periodicity still-life; `analysis`. | No full lyapunov, complexity, mutual information, statistics suite; no scientific validation. |
| Visualization | **V/P** | web palette; Python `palette`, `PNG/GIF`, state heatmap, density; optional matplotlib. | No 3D renderer; no interactive scientific plots guaranteed; no worker. |
| Plugins | **N/P** | 13 rule registry; `build_rule`; model-as-data; restricted expression. | No external plugin API; no dynamic loading; no sandbox; no plugin marketplace. |
| Distributed simulation | **N** | no networking in core; no cloud. | `PROJECT_SPEC` non-goal. |
| Collaboration | **N** | no accounts; no server; no CRDT. | no auth; no multi-user. |
| License | **N** | no `LICENSE` file in UCA checkout; package metadata inspect says no license? local `pyproject` no license verified; `web/package.json` private no license. | Proprietary/unlicensed currently; needs maintainer decision before reuse; no copying external code. See `LICENSE_AND_SECURITY_REVIEW.md`. |

## 2. Feature-by-feature comparison

Scale for external projects is not scored here; `PROJECT_COMPARISON.md` has 0-100 scoring. Cells below are concise capability evidence; `N/A` not applicable; `U` unknown. All external capability claims are from official repos/docs/source inspected in research lanes; no independent feature testing unless stated. 

### Core engine semantics

| Feature | UCA | CellPyLib | DynamicGrids.jl | Golly | Ready | CAX | CellularAutomata.jl (Martinuzzi) | NetLogo | TesseraGrid |
|---|---|---|---|---|---|---|---|---|---|
| General reusable engine | **V** model-as-data | **V** functional library | **V** Julia framework | **V** product/library | **V** RD/PDE CA | **V** JAX | **V** Julia | **V** platform | **V** Life C++ |
| Arbitrary dimensions | 1/2/3 **V** | 1D+2D **V**; 3D separate `cellpylib-3d` | arbitrary **V** | 2D + 3D **V** | 3D + mesh **V** | arbitrary **V** | arbitrary **V** | 2D + 3D | 2D |
| Arbitrary states | 2..65536 **V** | k-color **V** | typed states **V** | up to256 **V** | real fields + discrete **V** | discrete+continuous **V** | integer states **V** | any variables | binary/color variants |
| Rule types | 13 **V** | NKSRule/BinaryRule/Totalistic/Reversible/Asynchronous + custom BaseRule | Rule + wrappers **V** | B/S + RuleLoader + NCA etc **V** | runtime text rules **V** | Life/elementary + discrete/continuous + NCA **V** | common Life-like + custom **V** | many agents/turtles | GoL variants |
| Custom rule | restricted expression **V**; no plugin | custom BaseRule **V** | custom `applyrule` **V** | RuleLoader **V** | text rule **V** | custom perceive/update **V** | custom **V** | custom procedures | no arbitrary rule U |
| Neighborhoods | Moore/von Neumann/custom **V** | custom neighborhood **V**; periodic only | neighborhood types **V** | custom **V** | custom **V** | padding **V** | common + custom | flexible | Moore |
| Boundaries | 4 **V** | periodic only **V** | Wrap/Remove/Reflect + custom **V** | wrap/etc **V** | boundaries **V** | CIRCULAR/ZERO/REFLECT **V** | periodic **V** | many | wrap |
| Update modes | sync + sequential + random **V** | synchronous + async + reversible **V** | scheduling wrappers **V** | sequential internally; `step` N **V** | sync + async? **U** | synchronous **V** | synchronous **V** | tick order | synchronous |
| Reversible | **N** | **V** ReversibleRule | concept possible **U** | Life only reversible patterns not general reversible engine; `js-revca` separate **V** | reversible RD? **U** | reversible? **N** | **N** | **N** | **N** |
| Probabilistic/stochastic | **V** fixed PRNG | not core | stochastic rules **V** | RuleLoader scripts can random? **U** | RD noise? **U** | random init; stochastic NCA | not core | probabilistic | not core |
| Continuous | Lenia **V** | not conventional | numeric states **V** | `Ready` separate | **V** RD/PDE | **V** | **N** | **N** | **N** |
| Neural CA | **N** | **N** | not core | `Ready` NCA? **U**; `MarkovJunior` separate | not RD | **V** separate NCA | **N** | **N** | **N** |

### Determinism, semantics, reproducibility

| Feature | UCA | CellPyLib | DynamicGrids.jl | Golly | Ready | CAX | CellularAutomata.jl | NetLogo | js-revca |
|---|---|---|---|---|---|---|---|---|---|
| Normative written semantics | **V** `SEMANTICS.md` v1.0 | docs + tests | docs + source | source + docs | docs + source | docs + source | docs + source | docs | docs + analyzers |
| Cross-language parity | **V** Python+TS+reference | not applicable | not applicable | `bgolly` + scripts but not Python/TS UCA contract | not applicable | JAX not TS | not applicable | not applicable | JS+C++ `margolus-cpp` but not normative shared schema |
| Fixture golden files | **V** 38+RNG+init byte-identical | tests golden | tests | pattern fixtures; not UCA-style | tests | tests | tests | tests | tests |
| Deterministic PRNG pinned | **V** Mulberry32 + order | not core / no PRNG verified | RNG wrappers **V** but not UCA parity | no UCA PRNG; reversible exact | no UCA PRNG | explicit `jax.random.key`, not bitwise promise | not core | `random-seed`; `setup random...` not UCA | no random core; Margolus deterministic |
| int32 byte-exact + float tolerance | **V** int32; 1e-6 float | NumPy int; no cross-language | exact semantics; not UCA parity | integer cells exact; no UCA float contract | float; tolerance **U** | float32 XLA no bitwise promise | integer; no contract | no guarantee | integer reversible exact |
| Draw order pinned | **V** full-grid arrays + shuffle | **N** | not UCA | not UCA | **N** | not UCA | **N** | `random` order not pinned | **N/A** |
| Update order pinned | **V** sync; sequential row-major; random shuffled | sync + async; `BaseRule` order | scheduling | sequential | **U** | synchronous | synchronous | tick order | Margolus phases reversible |
| Seed sweeps | **V** experiments | seed manual | RNG | scripting | scripting | explicit key | manual | BehaviorSpace `repetitions`, seeds | not core |
| No code-as-model for safety | **V** restricted expression no eval | custom Python code | custom Julia code | RuleLoader sandbox? **U**; `bgolly` scripts | runtime text not arbitrary eval | custom Python | custom Julia | custom NetLogo | safe reversible pattern language |

### Serialization and interchange

| Feature | UCA | CellPyLib | DynamicGrids.jl | Golly | Ready | CAX | CellularAutomata.jl | NetLogo | Pattern DBs |
|---|---|---|---|---|---|---|---|---|---|
| JSON model schema | **V** JSON Schema 2020-12 | no UCA JSON | no UCA JSON | no | `.xml`, `.rds` | no UCA JSON | no | `.nlogo`, `.nlogox` | no |
| Strict validation structured errors | **V** `{code,message,path}` | Python errors | Julia errors | error strings | errors | pydantic/JAX errors | Julia errors | logs | no |
| Pattern formats | JSON patterns **V** | arrays | patterns | `.rle`, `.mc`, `.mcell`, `.lif`, `.cells`, `.LIFE`, `.json`, `.CA`, etc **V** | XML + mesh | arrays | arrays | `.nlogo` | `.rle`, `.cells`, LifeWiki etc **V** external |
| UCA model export | JSON **V** | no | no | not UCA | no | no | no | no | no |
| Simulation save/restore | `save/load`, `toDict/fromDict` **V**; history not persisted | no full sim state | outputs | pattern only; `lifealgo` state not full UCA | XML/mesh | no | no | `.nlogo` setup | no |
| Simulation history serialization | **N** | no | outputs | not full UCA | no | no | no | no | no |
| Language interop | Python+TS **V** | Python | Julia; Python/R? **U** | `bgolly`, scripting | OpenCL + app | JAX | Julia | NetLogo headless + Java + Python/R libs | no |
| Schema versioning | semantics v1.0 **V** | no UCA | no | no | version attr **U** | no | no | format version | no |

### History / time travel

| Feature | UCA | CellPyLib | DynamicGrids.jl | Golly | js-revca | NetLogo | Notes |
|---|---|---|---|---|---|---|---|
| Step backward | `step_back` **V** | `reverse_rule` + `evolve` backward **V** for reversible | possible **U** | timeline backward **V** | `step back` **V** reversible | no built-in | UCA uses snapshot; js-revca uses algebra; Golly uses timeline. |
| Undo/redo | step_back only **P**; no redo | manual reversible | **N** verified | timeline includes redo **V** | `step back`/`step forward` **V** | no | no PRNG restore UCA. |
| Snapshotting | capped64 **V** | manual | outputs | sparse state | internal **U** | no | UCA simple. |
| Delta encoding | **N** | no | no | Golly timeline uses efficient timeline? source **U**; not full claim | no | no | research in architecture. |
| Checkpointing | model JSON + initial state manual **P**; no API | manual | outputs | pattern save | pattern | `export-world` | no automatic checkpoint API UCA. |
| Deterministic replay | partially possible manually **P** | reversible + no RNG | RNG; outputs | scripting + seeds not UCA contract | exact reversible | BehaviorSpace repeat | UCA does not expose RNG state. |
| Branching histories | **N** | manual | no | timeline not branching verified | reversible analyzers; not branch | no | research direction. |

### Rendering and visualization

| Feature | UCA | CellPyLib | DynamicGrids.jl | Golly | Ready | CAX | CellularAutomata.jl | NetLogo | js-revca | Vivarium | gpu-io |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CLI output | ASCII/stats **V** | Python; `cellpylib.visualization` | text + plots | `bgolly` | CLI app | Python | text + plots | headless | pattern analyzers | no | no |
| Image output | PNG/GIF optional **V** | Matplotlib | plots | PNG etc | mesh app | plots | Plots.jl | export | no | canvas | GPUComposer render |
| Canvas2D | **V** | no web | no web | desktop app | no web | no | no | no | Canvas2D | OffscreenCanvas | WebGL |
| WebGL | **N** | no | no | no web verified | no | no | no | no | Canvas2D | no WebGL | **V** WebGL1/2 |
| WebGPU | **N** | no | no | no web verified | no web verified | no web verified | no | no | no | **V** WebGPU-only | WebGPU planned not delivered **V claim** |
| OffscreenCanvas | **N** | no | no | no | no | no | no | no | no | **V** | no |
| Worker rendering | **N** | no | no | no web verified | no | no | no | no | no | **V** worker + render | no SAB verified |
| 3D rendering | 2D slice **P** | no web | no web | 3D Golly | 3D Ready | no web | no | 3D NetLogo | no | no UCA | no |
| Viewport zoom/pan | web studio **V** 2D | no | no | desktop zoom | desktop | no | no | no | no | no | no |
| Interactive editing | **V** | no web | no | **V** | **V** | no | no | **V** | analyzers; not UCA editor | no | no |
| Scientific plots | stats **P** | Matplotlib **V** | Plots **V** | stats | outputs | plots | Plots.jl **V** | BehaviorSpace + plots | pattern analyzers | no | no |
| Incremental rendering | **N** full redraw | no | no | optimized app | no | no | no | no | no | GPU | GPU |

### Parallel execution and performance

| Feature | UCA | CellPyLib | DynamicGrids.jl | Golly | Ready | CAX | CellularAutomata.jl | TesseraGrid | CUDA refs | WebGPU refs |
|---|---|---|---|---|---|---|---|---|---|---|
| Current performance | NumPy vectorized **V**; local table | pure NumPy; no optimized verified | CPU threaded + GPU **V** source; no UCA compare | HashLife + sparse **V**; no UCA compare | OpenCL **V**; no UCA compare | JAX CPU/GPU **V**; author claim no UCA compare | basic Julia; no UCA compare | C++ Life; no UCA compare | not UCA | not UCA |
| SIMD | NumPy internals **U**; no explicit | no | no UCA | no | no | XLA | no explicit | no | explicit AVX2 external no license | no |
| Multithreading | **N** UCA | no | `SingleCPU`, `ThreadedCPU` **V** | `threaded`? **U**; `bgolly` not UI | OpenCL | XLA; not sequential parity | Julia threads **U** | no | OpenMP **V** external | workgroups |
| Multiprocessing | experiment outer possible **P**; no core | no | no | `bgolly` separate | no | JAX multi-device **V** | Julia processes **U** | no | CUDA | no |
| GPU | **N** | no | `CuGPU` **V** | OpenCL GPU `Ready` separate; Golly no web | **V** OpenCL | `CuGPU` + `GPU` **V** | no core | no | **V** external | **V** external |
| CUDA | **N** | no | `CuGPU` uses CUDA.jl **V** | no web | `RD` OpenCL not CUDA | `CuGPU` | no | no | **V** external | no |
| OpenCL | **N** | no | no | `Ready` separate | **V** | no | no | no | no | no |
| WebGPU | **N** | no | no web | no | no web | no web verified | no | no | no | **V** external |
| WebGL | **N** | no | no web | no | no web | no | no | no | no | no | **V** external |
| WebAssembly | **N** | no | no | no web | no | no | no | no | no | no | no |
| Web Workers | **PLAN/N** | no | no | no | no | no | no | no | no | worker rendering **V** | no |
| SharedArrayBuffer | **N** | no | no | no | no | no | no | no | no | no verified | no |
| Sparse grid | **N** dense cap | no | no | **V** Golly; `GOLDE` external | no | no | no | no | no | no | no |
| Chunk-based | **N** | no | no | sparse quadtree **V**; `chopikus` external | no | no | no | no | no | `u32` chunks external no UCA | no |
| Infinite grid | **N** | periodic finite | finite | **V** Golly; external chunked no license | finite + mesh | finite | finite | finite | finite | finite + wrapping | no |
| Incremental updates | **N** simulation | no | no | optimized | no | no | no | no | no | no | no |
| Bit-packed | **N** | no | no | quadtree not bitword verified | no | no | no | no | **V** external no license | `u32` ids not bit-pack cells | `u32/f32` packing external no license |
| Memory cap | 2^24 **V** | no cap verified | no | sparse no cap | no | no | no | no | no | GPU bounds | GPU bounds |
| Precomputed neighbor tables | **N**; `docs/PERFORMANCE.md` PLAN | no | no | no UCA | no | no | no | no | no | no | no |

### Scientific use, experiments, and analysis

| Feature | UCA | CellPyLib | DynamicGrids.jl | Golly | Ready | CAX | CellularAutomata.jl | NetLogo | Golly `js-revca` / `chouca` |
|---|---|---|---|---|---|---|---|---|---|
| Reproducible experiments | **V** seed; JSON; fixture; sweep | seed manual | RNG + outputs | scripting | scripting | `jax.random.key`; `jax.vmap`; no UCA contract | no contract | BehaviorSpace **V** | js-revca no RNG; `chouca` seed? not UCA |
| Parameter sweeps | **V** dotted path CSV/JSON | manual | manual | scripting | scripting | `jax.vmap`; not CLI sweep verified | manual | BehaviorSpace **V** | `chouca` inference **V** external |
| Batch runs | **V** experiment; no distributed | manual | outputs | `bgolly` | `bgolly`/CLI | `jax.vmap`; `pmap` | no | BehaviorSpace headless **V** | `chouca` inference; NetLogo |
| Repetitions/seeds | **V** seeds; no auto mean/std UCA | manual | manual | scripting | scripting | `jax.random`; no UCA | manual | BehaviorSpace repetitions + aggregate **V** external | no |
| Statistical analysis | population/density/entropy/periodicity **P** | entropy/mutual info **V** external | outputs | stats | outputs | no core | no core | BehaviorSpace **V** external | no core |
| Rule discovery | **N** | no | no | no | no | no | no | no | external `GP`/`Lohn` not UCA; `chouca` model inference external |
| Reversible CA | **N** | ReversibleRule **V** | no verified | not general | no verified | no verified | no | no | js-revca **V** external; `margolus-cpp` |
| Neural CA | **N** | no | no | no verified | no | **V** separate subcategory | no | no | no; `NCAtorch` external |
| Artificial life | patterns **P**; no evolution | `Lenia` external | no | Life | Ready | NCA; `Lenia` external; `FlowLenia` external | Life | `digital-ecosystem` external no CA contract | no |
| Computational physics | discrete + Lenia **P** | no | no | no | **V** RD/PDE | no core | no | no | no |
| Computational biology/ecology | discrete scientific models **P**; no domain solver | no | no | no | `CompuCell3D` external | no | no | no | `chouca` ecology external |
| Visual analytics | stats **P**; no heatmap panel verified | Matplotlib | Plots | stats | outputs | plots | Plots | NetLogo plots + BehaviorSpace | analyzers external |
| Heatmaps | render grid; no separate heatmap **P** | Matplotlib | Plots | no | no | no | no | no | no |

### UX and product

| Feature | UCA | Golly | CAX | CellularAutomata.jl | NetLogo | TesseraGrid | GPU web projects |
|---|---|---|---|---|---|---|---|
| Pattern editor | **V** | **V** | no web | no | **V** | no | no |
| Rule editor | **V** restricted expression + params | RuleLoader + GUI | custom Python | custom Julia | custom NetLogo | no | shader/rebuild external |
| Model library | 20 **V** | formats + library | no UCA library | no | models | no | no |
| Transport controls | **V** | **V** | no web | no | **V** | no | no |
| In-browser experiment UI | **V** sweep panel | no | no web | no | BehaviorSpace separate | no | no |
| Import/export UI | **V** JSON | **V** formats | no web | no | no | no | no |
| Keyboard shortcuts | **V** | **V** | no | no | no | no | no |
| Mobile-first | **V** claim + CSS; no full audit | no | no | no | no | no | no |
| Accessibility | not independently audited **U** | not verified **U** | not verified **U** | not verified **U** | not verified **U** | not verified **U** | not verified **U** |
| Collaboration | **N** | no | no | no | no | no | no |
| Headless mode | Python CLI + `bgolly` external | UCA CLI **V** | Python **V** | no UCA | NetLogo headless external | CLI | no |

### Extensibility and licensing

| Feature | UCA | CellPyLib | DynamicGrids.jl | Golly | Ready | CAX | CellularAutomata.jl | NetLogo |
|---|---|---|---|---|---|---|---|---|
| Extension point | restricted expression + custom offsets; 13 registry | custom BaseRule **V** | custom `applyrule` **V** | RuleLoader **V** | text rule **V** | custom perceive/update **V** | custom **V** | custom procedures **V** |
| Plugin system | **N** | no package plugin verified | Julia package **V** | no UCA plugin; RuleLoader tables | no | Julia/Python ecosystem | Julia package | libraries |
| Sandbox | restricted expression no eval **V** | Python code no sandbox | Julia code no sandbox | RuleLoader not full sandbox **U**; scripts can be untrusted | text no arbitrary eval | Python no sandbox | no | no |
| License | **no license in checkout** | Apache-2.0 | MIT raw verified; API NOASSERTION | GPL-2.0-or-later | GPL-3.0-only | MIT | MIT (`CellularAutomata.jl` Martinuzzi verified; `natj/CellularAutomata.jl` MIT verified) | GPL-2.0 | varies; `js-revca` MIT; `chouca` GPL-3.0 |
| Source-code reuse into UCA | currently no; decide license first | possible subject to Apache + review | possible subject to MIT + review | not without GPL review | not without GPL review | possible subject to MIT + review | possible subject to MIT + review | not without GPL review | see `LICENSE_AND_SECURITY_REVIEW.md` |

## 3. Gap matrix: what UCA lacks relative to best references

| Gap | Current UCA | Best external reference(s) | Why it matters | Recommendation class |
|---|---|---|---|---|
| Reversible CA | N | CellPyLib `ReversibleRule`; `dmishin/js-revca` MIT; `margolus-cpp` MIT; `RyanJK5/GOLDE` Life-only | Time reversal, physics-inspired CA, analyzers. UCA has snapshot step_back but not inverse rule. | **Reimplement/adapt concept**; not core v0.1.0; new contract if added. |
| Async/random-subset mode | `asynchronous_random_subset` reserved/rejected | CellPyLib async; DynamicGrids scheduling; UCA `random` already full random order | UCA has random full order; no subset. | Monitor; only add explicit semantic version. |
| Sparse/unbounded | N dense cap | Golly GPL; `GOLDE` MIT; `chopikus` no license | Large sparse Life. | Research; separate engine; don't break UCA contract. |
| HashLife acceleration | N | Golly GPL; `GOLDE` MIT; `johnhw/hashlife` MIT; `gpujs` no | Huge Life speedups. | Adapt concept for Life-like only; no general UCA; license. |
| GPU | N | DynamicGrids CuGPU; CAX; `GOLDE`; `vivarium` MIT; `gpu-io` MIT; `bryanoliveira` MIT; `Golly Ready` GPL; `FLAMEGPU` AGPL | Speed for synchronous large grids. | Long-term; CPU + parity first; no sequential GPU. |
| Web Worker | PLAN/N | HexLife MIT; `cazala` MIT; `LifeLab` no license; `AlexDaProgrammer` MIT; `vivarium` | UI responsiveness. | Implement first; no claim faster. |
| WebGL/WebGPU rendering | N | gpu-io MIT; `vivarium` MIT; `piellardj` no license; `thi-ng` Apache; `cazala` | Large rendering; GPU compute. | Canvas first; optional WebGPU synchronous. |
| Full 3D rendering | 2D slice | Golly 3D; `Golly Ready`; `MarkovJunior` 3D; `NetLogo` 3D | 3D CA inspection. | Separate renderer; not engine semantics. |
| Neural/differentiable CA | N | CAX MIT; `FlowLenia` **NO_LICENSE_FOUND**; `Growing NCA` CC-BY-4.0; `DiffLogic CA` license unverified; `NCAtorch` MIT | Research frontier. | Separate subcategory; don't claim UCA; license. |
| Continuous RD/PDE | Lenia **V** but not general | `Golly Ready` GPL; `chouca` GPL; `DynamicGrids` | Scientific modeling. | Keep Lenia; not claim full PDE; separate if needed. |
| Statistical experiment suite | Basic **P** | NetLogo BehaviorSpace; `CellPyLib` entropy; `chouca` inference | Rigorous science. | Add seeds repetitions mean/std CI; no auto inference first. |
| Rule discovery | N | `MarkovJunior` MIT; GP/Lohn research; `chouca`; `Lenia` | Explore rules. | Research only; not core. |
| Pattern interchange | JSON only | Golly formats; LifeWiki; `js-revca` analyzers | Reuse patterns. | Add `.rle` read/write later; no code copying. |
| Accessibility / responsive audit | not audited | not verified external | Inclusive web. | Test; not claim. |
| Collaboration/distributed | N non-goal | `FLAMEGPU` not CA; not UCA; no verified CA collaborative engine in shortlist | Large teams. | Not recommended currently. |
| Plugin system | N | CellPyLib BaseRule; DynamicGrids; Golly RuleLoader; CAX; NetLogo | Extensibility. | Keep contract-first; no unsandboxed plugins; consider plugin after stable API. |
| License | no LICENSE | external licenses vary | Legal reuse. | Add project license; do not copy external. |
| Cross-language sequential parity | partial documented gaps | not external; UCA baseline | Correctness. | Prove/fix or version explicitly; see baseline. |

## 4. What UCA already does better than shortlisted projects

Own engineering assessment, not marketing:

1. **Normative cross-language contract:** `docs/SEMANTICS.md` v1.0 + JSON Schema + strict `{code,message,path}` + independent naive reference + generated byte-identical shared fixtures + full gate. Most external projects are single-language. 
2. **Two production engines + reference:** Python/NumPy and TypeScript/typed arrays not translated from one another; verified 201+93 tests and fixture regeneration. 
3. **Explicit stochastic semantics:** Mulberry32 exact wrapping, seed0, full-grid draw order, sequential shuffle, no hidden OS randomness; external GPU projects often don't preserve PRNG. 
4. **Model-as-data safety:** 13 rule types + restricted expression grammar; no arbitrary eval; strict validation; no external code required. 
5. **Product completeness for small/medium CA:** 1D/2D/3D, 4 boundaries, arbitrary neighborhoods, 13 rules, patterns, editing, live stats, sweeps, CLI, web studio, optional visualization; many references are libraries only. 
6. **Honest baseline:** known limitations documented; no GPU/sparse/worker claims; no fabricated benchmarks; `docs/PERFORMANCE.md` measured + says deliberate non-optimizations. 
7. **Capacity engineering:** max cells cap, max states, max offsets, history cap, memory notes; no unbounded claims. 

## 5. Correctness and semantic gaps to close before optimization

- **Sequential/random parity caveats:** documented baseline research found possible differences in Python vs TS in sequential/random scalar paths (e.g. padding handling, `x/y/z` context, continuous boundary, noise rounding, initialization centered/3D). UCA normative contract says sequential/random compared only within same mode; but product goal "same model same evolution" needs explicit scope. **Recommend verify/fix within-mode parity; don't claim full cross-language async parity until tests.** This is a correctness finding, not a perf suggestion. 
- **Expression parity:** restricted grammar shared but scalar edge cases need tests (`r()`, `pi/e`, `and/or/not`, `%`, rounding, non-finite, unknown names). **Verified shared fixtures pass; insufficient edge coverage noted.** 
- **Continuous boundary semantics:** Python padded vs TS skip-null research note; float 1e-6; boundary tests needed. 
- **PRNG restore:** step_back not RNG restore; no replay API. 
- **Serialization:** no history serialization; no pattern interchange beyond UCA JSON. 
- **Schema/runtime mismatch:** `additionalProperties` strict in JSON schema; Python validator not full JSON Schema additional props in every path; normative says strict. **Review.** 
- **License:** no UCA license; don't copy external. 

## 6. Feature classification for UCA next work

| Classification | Features |
|---|---|
| **Already implemented verified** | model-as-data; 13 rules; 1D/2D/3D simulation; 4 boundaries; custom neighborhoods; sync+sequential+random; int32/float32; Mulberry32; strict validation; shared fixtures; Python+TS+reference; CLI; web studio; patterns; sweeps; basic analysis; canvas; history64. |
| **Implemented insufficiently tested** | scalar sequential/random edge parity; expression edge cases; continuous boundary parity; 3D rendering slice; mobile/accessibility; large-state rendering; Python installed-package data path; history PRNG restore not implemented. |
| **Partially implemented** | continuous (Lenia only); history (step back only); rendering 3D; scientific analysis; visualization; experiments; license restricted expression extension; `web/src/workers` empty. |
| **Planned** | Web Worker offload; precomputed neighbor index; sparse active set; WebGL rendering; full 3D rendering; additional optimizations per `docs/PERFORMANCE.md`/`docs/ROADMAP.md`. |
| **Not implemented** | GPU/CUDA/OpenCL/WebGPU/WebGL/WASM; SAB; sparse/unbounded; reversible rule; async random subset; plugin system; collaboration; distributed; auto rule discovery; neural CA; full reversible history; `.rle/.mcell` import; `.nlogo`; no license. |
| **Unknown** | external benchmarks not re-run; accessibility; some external project internals; UCA license intent; no formal proofs. |

## 7. Source anchors

- UCA: `docs/SEMANTICS.md`, `docs/ARCHITECTURE.md`, `docs/PROJECT_SPEC.md`, `docs/PERFORMANCE.md`, `docs/ROADMAP.md`, `docs/TECH_STACK.md`, `shared/schemas/model.schema.json`, `shared/models/`, `shared/patterns/`, `shared/fixtures/`, `python/uca_engine/`, `web/src/`, `scripts/verify.sh`, `scripts/bench.py`, local `AGENTS.md`. 
- External: `REFERENCES.md`; `PROJECT_COMPARISON.md`; `ARCHITECTURE_DEEP_DIVE.md`; `PERFORMANCE_TECHNIQUES.md`; `LICENSE_AND_SECURITY_REVIEW.md`. 

## 8. Parity gap update (2026-12-03)

The correctness gaps listed in §5 were re-tested with a 115-case three-way
matrix (`docs/research/PARITY_VALIDATION_REPORT.md`). Status changes:

- **Sequential/random parity caveats — closed for tested cases.** The Python
  padded-halo defect was real and is fixed. All 36 immediate-visibility cases
  now agree across Python, TypeScript and (where supported) the reference.
- **Expression parity — partially closed.** `pi/e`, boolean operators,
  division by zero, `r()` and constant scalar results are now covered.
  Fourteen expression cases agree between the two production engines, but the
  reference does not implement `expression`, so this remains two-way evidence.
- **Continuous boundary semantics — tested, no divergence.** All four
  boundaries for Lenia agree within `1e-6`. The pad/skip difference is not
  observable under the current normalised kernel; it remains a structural risk
  if kernel or background semantics change.
- **PRNG restore — still open.** `step_back` does not restore RNG state and
  there is no replay API. This is a deliberate contract limitation, not a
  parity defect.
- **Serialization — still open for parity.** `to_dict`/`toDict` snapshots are
  not compared across engines and contain no history or RNG state.
- **Initialisation parity — still partial.** The matrix uses `from_array`.
  `shared/fixtures/initialization.json` covers the init modes but compares each
  engine to rounded fixture data, not three-way raw frames. The `noise`
  rounding difference remains a documented caveat.
- **Schema/runtime mismatch and licensing — unchanged.**

New gaps found by the matrix:

- Expression has no independent oracle.
- 3D coverage is four cases; no 3D pattern or centred initialisation.
- float32 coverage is Lenia only.
- Unsupported configurations are not asserted as negative cases.
