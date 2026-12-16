# Technical idea classification — evidence, scope, and recommendation

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

> **Historical audit record (2026-12-01), preserved for traceability.** This classification records the audit as performed; it is not silently rewritten. Post-audit corrections and the consolidated technique view are in `CORRECTION_LOG.md` and `RESEARCH_CONSOLIDATION.md`. Where this document and those newer evidence-backed records differ, the newer record supersedes it.

**Audit date:** 2026-12-01  
**Purpose:** Phase 4 classification only; **no implementation**. Categories are deliberately conservative. `PROVEN` means evidence supports **the stated scope**, not that UCA adopted it, reproduced every external test, measured performance, or has legal permission. `UNVERIFIED` means not established here; `EXPERIMENTAL` means promising direction requiring prototype/tests; `UNNECESSARY` means no need for UCA in current scope or would harm semantics. A technique can appear in multiple scopes; table assigns primary classification.

## Classification rubric

| Class | Meaning | Evidence bar |
|---|---|---|
| `PROVEN-LOCAL` | Implemented in current UCA and verified source + tests/fixtures/gate for stated scope. | Local source + current `scripts/verify.sh` evidence; no performance inference; known edge gaps listed. |
| `PROVEN-EXTERNAL` | Real external implementation/source + tests in project; not necessarily UCA-compatible. | Canonical source + current source + license note; no independent external re-run; no UCA proof; no adoption. |
| `UNVERIFIED` | Concept has some evidence but key correctness/perf/security/license facts unresolved. | Missing tests, stale source, conflicting facts, no reproduction. |
| `EXPERIMENTAL` | Promising optional backend/feature not in current UCA; needs prototype, contract, fallback, parity, security, perf. | Not rejected; not called safe/proven; no app change. |
| `UNNECESSARY` | No value for UCA current contract, or conflicts with semantics/scope. | Explain why; can revisit with separate versioned contract. |
| `RESEARCH-ONLY` | Scientific/source concept; no UCA feature inference. | Not same as proven engine technique. |

`NO LICENSE SAFE COPY` is not a classification; no-license/external source does not change classification into `UNNECESSARY` automatically, but adoption requires separate licensing. `PROVEN` never implies `MIT`.

---

## 1. Proven local UCA mechanisms

| ID | Technique | Classification | Evidence / exact scope | Caveats / recommendation |
|---|---|---|---|---|
| `T-UCA-MODEL` | **Model-as-data strict JSON** | `PROVEN-LOCAL` | `docs/SEMANTICS.md`; `shared/schemas`; `validateModel`; CLI `uca validate`; `shared/models`; `shared/patterns`; no arbitrary code in model; verified green. | Runtime/schema mismatches `P1-07`; no plugin; `ADR-001`. |
| `T-UCA-CONTRACT` | **Normative `SEMANTICS.md v1.0`** | `PROVEN-LOCAL` | contract version separate from app; source + fixtures + reference; no silent clamp semantic change intended. | prose/source conflicts `P1-05`,`P1-06`,`P1-08`,`P2-14`; don’t claim perfection; `ADR-002`,`ADR-003`. |
| `T-UCA-13-RULES` | **13 built-in rules + restricted expression** | `PROVEN-LOCAL` | registry `buildRule`; dual `step_sync`+`cell_value`; `stepSync`+`cellValue`; shared fixtures; safe parser no `eval`; `continuous` synchronous. | not exhaustive edge tests; expression nuances; no arbitrary external rule; `ADR-015`. |
| `T-UCA-SYNC` | **Synchronous scheduling read-previous/write-next** | `PROVEN-LOCAL` | normative; Python padded source; TS clone; random draws before commit; no async. | cross-language int32 exact + float1e-6 scope; `ADR-002`. |
| `T-UCA-SEQ` | **Sequential immediate-visibility order** | `PROVEN-LOCAL scope`; cross-engine `UNVERIFIED` | row-major `sequential`, no reorder; immediate writes; docs says compared only same mode. | Python padded difference `P1-09`; `ADR-005`. |
| `T-UCA-RANDOM` | **Random update order** | `PROVEN-LOCAL scope`; cross-engine `UNVERIFIED` | Mulberry32 Fisher-Yates descending; immediate; same-mode only; no asynchronous subset. | cannot reorder for perf; `ADR-004`,`ADR-005`. |
| `T-UCA-BOUNDARY` | **4 boundary modes + exact mapping** | `PROVEN-LOCAL` | periodic/dead/reflective/clamp; repeated reflective fold; `dead` background; no shrink. | continuous Python/TS `dead` differs `P1-08`; custom boundary `UNNECESSARY current`. |
| `T-UCA-NEIGHBORHOOD` | **Moore/vonNeumann/custom offset lists** | `PROVEN-LOCAL` | arbitrary dims offsets; sorted unique lexicographic; zero removed; max4096; no named hex runtime. | no custom neighborhood callback; no external generator API; no order changes. |
| `T-UCA-STATE` | **int32/float32 dense state** | `PROVEN-LOCAL` | int32 exact; float32 `1e-6`; no float64/float16 core; no arbitrary precision; `dtype`. | float accumulation order differs; no silent rounding; `ADR-003`. |
| `T-UCA-PRNG` | **Mulberry32 exact cross-language** | `PROVEN-LOCAL` | exact32; seed0; order/draw counts; no OS randomness; shared RNG; no reorder. | current no PRNG reset/restore; no worker/GPU parity; `ADR-004`. |
| `T-UCA-OUTPUT-PRECISION` | **Output rounding + clamp for expression** | `PROVEN-LOCAL source`; edge `UNVERIFIED` | `floor(v+.5)`,0..states-1; `continuous` clip; Python/TS; no warning actual. | normative warning conflict `P1-06`; no silent clamp research. |
| `T-UCA-PY-TS` | **Independent Python + TS implementations** | `PROVEN-LOCAL` | no code translation requirement; strict TS; typed arrays; API mirror; own sync shared JSON; reference no `uca_engine`; shared fixture gate. | not perfect edge parity; no third WASM; no `PROJECT_REPORTED`. `ADR-003`. |
| `T-UCA-REFERENCE` | **Naive independent reference** | `PROVEN-LOCAL` | `scripts/reference_impl.py`, no `uca_engine` imports; fixture oracle; no production speed. | cannot be performance engine; `ADR-003`. |
| `T-UCA-FIXTURES` | **Generated byte-identical shared fixtures** | `PROVEN-LOCAL` | `scripts/gen_fixtures.py`; `scripts/gen_rng_fixtures.py`; `scripts/verify.sh`; manifest; int32/float policy; no hand edit. | no complete checkpoint fixtures; no schema runtime proof; no perf regression. `ADR-003`,`ADR-014`. |
| `T-UCA-STRICT-ERRORS` | **Structured model error `{code,message,path}`** | `PROVEN-LOCAL` | `SpecError`; CLI `error[code]`,exit1,no raw traceback; `bad_json`,etc. | actual full strictness limited `P1-07`. |
| `T-UCA-VALIDATION` | **Cross-field validation + caps** | `PROVEN-LOCAL scope`; full parity `UNVERIFIED` | life/elementary/generations; dims; states; `MAX_CELLS`; offsets; sigma; etc. | `additionalProperties`, `id`, finite, `from_array`, rule-specific nuances; `P1-07`. |
| `T-UCA-SCHEMA` | **JSON Schema 2020-12** | `PROVEN-LOCAL schema`; runtime parity `UNVERIFIED` | `model.schema`,`initialization`, per-model; `additionalProperties` where set; `dtype`; no `boundary.background`; no arbitrary rule. | not automatically full runtime; `P1-07`; `ADR-014`. |
| `T-UCA-INIT` | **Initialization types** | `PROVEN-LOCAL scope`; edge `UNVERIFIED` | empty/uniform/random/random_states/noise/centered/pattern/from_array; exact PRNG in contract; `reset`. | noise/3D/pattern/from_array issues; no external RLE; `P1-09`,`P1-10`,`P1-11`. |
| `T-UCA-DENSE` | **Dense typed arrays** | `PROVEN-LOCAL` | contiguous row-major; `Int32Array/Float32Array`; NumPy; no object cells; cap. | no sparse/unbounded; no chunk; no bitpacking; `ADR-008`. |
| `T-UCA-CAP` | **`MAX_CELLS=1<<24`, `MAX_STATES=65536`, `MAX_OFFSETS=4096`** | `PROVEN-LOCAL` | memory/correctness scope; no unbounded claim. | does not prevent CPU/expression DoS; security limits need more; `P2-18`. |
| `T-UCA-DOUBLE-BUFFER-SYNC` | **Staged output / separate destination for synchronous** | `PROVEN-LOCAL` | Python returns new, TS `clone`, reads previous, writes staged; no alias in verified fixtures. | no proof no alias in every consumer; `ADR-009`. |
| `T-UCA-WORK-SYNC` | **Work array immediate visibility for sequential/random** | `PROVEN-LOCAL per engine`; cross-engine `UNVERIFIED` | TS work clone; Python grid output copy + padded original; `ADR-009` careful separation. | Python padded stale boundary `P1-09`; don’t call both same algorithm; no acceleration. |
| `T-UCA-HISTORY` | **Full snapshot history + `step_back`** | `PROVEN-LOCAL` | copy before step; default64; `history_limit`; no redo; no PRNG; not serialized. | no hard cap source; no full replay; `ADR-010`. |
| `T-UCA-RESET-SEMANTICS` | **`reset/clear/randomize` current semantics** | `PROVEN-LOCAL` | reset model initialization; clear0; randomize random; generation/history; no RNG reset; original error `P0-04`. | no hidden PRNG reset; `ADR-004`. |
| `T-UCA-STATE-SAVE` | **Model JSON + grid `toDict/save/load`** | `PROVEN-LOCAL scope` | separate model; `to_dict/from_dict`,`save/load`,`toDict/fromDict`; generated fixtures. | no full checkpoint; no PRNG; history not saved; cross-language nuances; `ADR-014`. |
| `T-UCA-3D-ENGINE` | **1D/2D/3D simulation** | `PROVEN-LOCAL engine scope`; `UNVERIFIED full parity` | dims; `[w]`,`[h,w]`,`[d,h,w]`; offsets; no4D. | `centered`,pattern,continuous,rendering; no full3D viewer; `ADR-013`. |
| `T-UCA-CANVAS2D` | **Canvas2D rendering separation** | `PROVEN-LOCAL` | `renderGrid`, `ImageData`,`Uint32Array`,single `putImageData`,rAF,zoom/pan,3D slice; no worker/GPU. | no rendering perf measured; no immutable full snapshot requirement current; `ADR-011`. |
| `T-UCA-PALETTE` | **Palette/discrete/continuous rendering** | `PROVEN-LOCAL` | palette; states; typed output; no science claim. | large state rendering not benchmarked. |
| `T-UCA-PATTERNS` | **Bundled pattern library + synced model JSON** | `PROVEN-LOCAL` | 20 models;9 patterns; generated shared and web copies; `PatternLibrary`. | no RLE/LifeWiki/MCell;3D weak; no untrusted plugin. `ADR-014`. |
| `T-UCA-EXPERIMENTS` | **Parameter sweeps/seeds** | `PROVEN-LOCAL scope` | dotted path; seeds; CSV/JSON; web sweep; `uca experiment`. | no distributed; no nested proof; no auto stats/optimization; no checkpoint resume. |
| `T-UCA-ANALYSIS` | **Basic population/density/stateCounts/entropy/periodicity/still-life** | `PROVEN-LOCAL scope` | `statistics`, `analysis`; no scientific validation. | no Lyapunov/complexity/mutual information full suite; no NCA; `RESEARCH-ONLY`. |
| `T-UCA-CLI` | **CLI `uca list/run/validate/experiment/patterns/init`** | `PROVEN-LOCAL` | Python; module invocation; no candidate scripts. | no `uca` without editable install; no cloud; no package provenance. |
| `T-UCA-VIZ` | **Optional Python visualization/PNG/GIF** | `PROVEN-LOCAL optional extra` | `matplotlib` `[viz]`, palette, renderer; no core requirement. | no independent rendering bench; no 3D; no worker. |
| `T-UCA-NO-PLUGIN` | **No dynamic arbitrary code plugins** | `PROVEN-LOCAL safe baseline` | no model code; no external rule registry; restricted expression. | no plugin system; safe optional plugin not implemented; `ADR-015`. |
| `T-UCA-NO-GPU` | **No GPU/Web Worker/WASM/SAB current** | `PROVEN-LOCAL absence` | source absent; empty worker; no COOP/COEP; no worker semantics. | `NOT IMPLEMENTED`, not `IMPOSSIBLE`; no performance; `ADR-006/7/12`. |
| `T-UCA-NO-SPARSE` | **No sparse/unbounded current** | `PROVEN-LOCAL absence` | dense; cap; no chunks; no infinite. | no PRNG semantics for sparse; `ADR-008`. |
| `T-UCA-NO-REVERSIBLE` | **Snapshot `step_back` not reversible CA** | `PROVEN-LOCAL distinction` | history restore not inverse rule; no PRNG restore; no Margolus; no `ReversibleRule`. | external `js-revca`/CellPyLib not current; `ADR-010`,`ADR-017`. |
| `T-UCA-NO-NCA` | **No neural/differentiable CA current** | `PROVEN-LOCAL absence` | no JAX/PyTorch/NCA; `expression` not NCA. | CAX/FlowLenia/NCAtorch separate; no claim. |

---

## 2. Externally proven source/technique vs UCA compatibility

`PROVEN-EXTERNAL` never means UCA implemented, tested, performance, or license. `UNVERIFIED` applies where original source-level claims conflict. No source copying is recommended.

| ID | Technique | Classification | Primary external evidence | UCA relevance / required checks |
|---|---|---|---|---|
| `T-CELLPYLIB-BASERULE` | `BaseRule`, `NKSRule`, `BinaryRule`, `TotalisticRule`, `ReversibleRule`, `AsynchronousRule`, `evolve`, `evolve2d`, `evolve_block` | `PROVEN-EXTERNAL`, Apache2 source; no UCA reproduction | `lantunes/cellpylib`, `ca_functions`, `ca_functions2d`, `rule_tables`, tests. | Rule abstraction + reversible/async tests; not drop-in UCA; no PRNG; periodic only; `ADR-003`,`ADR-005`,`ADR-017`. |
| `T-DYNAMICGRIDS-RULES` | `Rule`, `applyrule`, `modifyrule`, `Ruleset`, wrappers `SetCell`,`SetGrid`,`SetNeighbors`,`Combine`,`Chain`,`Sequence`,`Repeat`,`Cycle`, `Buffer`,`Copy`,`Overflow`,`DoubleBuffer`,`UpdateCopy`, boundaries, sparse, outputs | `PROVEN-EXTERNAL`, raw MIT source; no UCA reproduction | `cesaraustralia/DynamicGrids.jl`, current `dev` source + tests. | Architecture reference; no Python/TS contract; current source paths `P1-03`; `ADR-008`,`ADR-009`. |
| `T-DYNAMICGRIDS-PROCESSORS` | `SingleCPU`, `ThreadedCPU`, `CuGPU`, scheduling | `PROVEN-EXTERNAL`, raw MIT; no UCA perf | `src/processors`,`src/gpu`,`src/atomic`,`src/sequencerules`, original `processors`. | optional backend idea; PRNG + immediate visibility; no silent CPU fallback; `ADR-006`,`ADR-012`,`ADR-017`. |
| `T-CAX-PERCEIVE-UPDATE` | `ComplexSystem`, `perceive`, `update`, padding modes, discrete+continuous, arbitrary N-dim | `PROVEN-EXTERNAL`, MIT; no UCA reproduction | `maxencefaldor/cax`, current `core/cs`,`core/perceive`,`core/update`,`cs`. | source-path `P1-02`; no UCA PRNG/int32/schema; `ADR-015`. |
| `T-CAX-JAX` | JAX/Flax XLA; explicit `jax.random.key`; batching; differentiation; float32 | `PROVEN-EXTERNAL`, MIT; no UCA reproduction | `CAX` source; current JAX APIs not audited. | optional separate backend, not default; no bitwise promise; no sequential GPU; `ADR-012`. |
| `T-CAX-NCA` | `NCAUpdate`,`MLPUpdate`,`ResidualUpdate`, NCA/Lenia/FlowLenia | `PROVEN-EXTERNAL`, MIT; `RESEARCH-ONLY` | `CAX core/update`,`cs`, current source. | NCA not conventional UCA; separate feature; no claim. |
| `T-GOLLY-LIFEALGO` | `lifealgo`, `setrule`,`step`,`draw`,`save`/`load`, pattern I/O, timeline, `bgolly`, `RuleLoader` | `PROVEN-EXTERNAL`, Golly GPL2+; no UCA reproduction | SourceForge Golly `gollybase`, `Help`, `bgolly`. | architecture inspiration only; no GPL copy; not UCA contract; `ADR-001`,`ADR-014`,`ADR-016`. |
| `T-GOLLY-HASHLIFE` | sparse unbounded HashLife quadtree; caching; exact generation; output equality | `PROVEN-EXTERNAL Golly`, `PROVEN-EXTERNAL GOLDE MIT`, `EXPERIMENTAL UCA separate` | `Golly hlifealgo`,`ghashbase`; `GOLDE`, `johnhw/hashlife`, `golback`. | **not compatible general UCA**; separate Life-only sparse version; no stochastic/full-grid parity; `ADR-008`,`ADR-017`. |
| `T-GOLDE-QUADTREE` | canonical quadtree DAG, `join`,`zero`,`successor`, cache; 8x8 65536; exact-N; torus; cancellation; GTest; packed texture | `PROVEN-EXTERNAL`, MIT; Life-only | `RyanJK5/GOLDE`, CI, tests. | no general UCA; no perf re-run; `ADR-017`. |
| `T-READY-RUNTIME-RULES` | runtime rules, continuous/discrete, RD/PDE,3D/mesh,OpenCL,VTK,CPU fallback | `PROVEN-EXTERNAL`, GPL3; no UCA reproduction | `GollyGang/ready`. | scientific reference; no copy; no UCA semantic change; `ADR-012`,`ADR-015`. |
| `T-FLAMEGPU-ARCH` | agent model, CUDA, typed API, message transport, scheduling, tests, PRNG | `PROVEN-EXTERNAL`, AGPL+commercial; `RESEARCH-ONLY` | `FLAMEGPU/FLAMEGPU2`. | no dense CA core; no GPU sequential; license blocks casual; `ADR-012`,`ADR-016`. |
| `T-CELLPYLIB-REVERSIBLE` | inverse/reversible rule + `reverse_rule`; backward evolve + inverse tests | `PROVEN-EXTERNAL`, Apache2; no UCA reproduction | `CellPyLib ReversibleRule`,`reverse_rule`,`evolve`; `RESEARCH_SUMMARY`. | no current UCA; separate contract/version; `ADR-010`,`ADR-017`. |
| `T-REVCA-MARGOLUS` | reversible Margolus blocks; `is_invertible`; pattern/rule analyzers; C++ parity original | `PROVEN-EXTERNAL`, MIT; no UCA reproduction | `dmishin/js-revca`,`margolus-cpp`. | separate update mode, no silent UCA reversible claim; no stochastic reversible assumption; `ADR-017`. |
| `T-WORKER-TRANSFERABLE` | one module worker/world; postMessage; transferable `ArrayBuffer`; recycling `RECLAIM_BUFFERS`; no pool; no SAB; cancellation | `PROVEN-EXTERNAL` examples; no UCA reproduction; `EXPERIMENTAL UCA` | `HexLife` earlier source (canonical current 404); `Vivarium`, `cazala`, `LifeLab`, original no-license; `PERFORMANCE`. | `ADR-006`,`ADR-007`; recheck canonical; no source-copy; output parity; fallback. |
| `T-OFFSCREEN-CANVAS` | `OffscreenCanvas` + `drawImage`, worker rendering | `PROVEN-EXTERNAL` examples; `EXPERIMENTAL UCA`; not current | `Vivarium`, `cellarium`, `GOLDE`, `cazala`, `Sandspiel` original. | separate rendering; no need for GPU; no UCA perf; `ADR-011`. |
| `T-RENDER-DOUBLE-BUFFER` | ping-pong textures / `numBuffers=2`, `newIds`, render targets | `PROVEN-EXTERNAL`, MIT; no UCA reproduction | `gpu-io`, `Vivarium`, `gpu-io`, `thi-ng`, `GOLDE`, `gpu.js`, `Sandspiel`. | no rendering vs simulation buffer conflation; no UCA GPU; `ADR-009`,`ADR-011`,`ADR-012`. |
| `T-TEXEL-PACKING` | pack cells in texture/word; 4x4 texels; 16xVRAM original | `PROVEN-EXTERNAL partial` + `UNVERIFIED` + `UNNECESSARY current` | `piellardj/game-of-life-webgl` no license; `sysl-lang`, original; `GPU-CA` packet coding separate. | reimplement only; no copy no-license; no UCA GPU; separate narrow Life backend. |
| `T-BITPACKING` | 1bit/cell,64-bit word; binary synchronous; custom boundary handling | `PROVEN-EXTERNAL partial`, no UCA current, `EXPERIMENTAL narrow` | `SIMDgameoflife` no license; `sysl-lang` ISC; `GOLDE`; `gpu-io` packing original; `Lemire`. | no stochastic/PRNG reorder; no float; no sequential; no current UCA; `ADR-008`,`ADR-017`. |
| `T-SIMD` | auto-vectorization; explicit AVX2/SSE/AVX512; SIMD loops | `PROVEN-EXTERNAL partial`, no UCA measured, `EXPERIMENTAL UCA` | `SIMDgameoflife`, `Lemire`, `bryanoliveira`, `TesseraGrid`, `DynamicGrids`, `sysl`. | profile; output equality; no random reorder; no no-license copy; no speed claim; `ADR-017`. |
| `T-CACHE-TILING` | cache blocking/tiling/halo; contiguous arrays; reuse scratch; hoisting | `PROVEN-EXTERNAL partial`, `UNVERIFIED UCA`, `EXPERIMENTAL` | `DynamicGrids`, `TesseraGrid`, `bryanoliveira`, `GOLDE`, original. | output order; boundary; memory; profile; `ADR-017`. |
| `T-PRECOMPUTED-NEIGHBORS` | precomputed neighbor index tables; boundary resolved once | `PROVEN-LOCAL PLAN original`, `UNVERIFIED perf`, `EXPERIMENTAL` | `docs/PERFORMANCE` deliberate nonopt, `DynamicGrids`, `ADR`. | sequential/random target original; memory; no PRNG change; measure; `ADR-017`. |
| `T-RING-SHIFT` | ring buffers/cyclic shifts for periodic sliding window | `UNNECESSARY current` | `PERFORMANCE` lists no recommendation; external periodic CA. | UCA has4 boundaries + custom offsets + immediate/random; no proof. |
| `T-SPARSE-ACTIVE-SET` | sparse active-set tracking; dirty simulation cells | `EXPERIMENTAL`, no current | `Golly`,`GOLDE`,`DynamicGrids`,`chopikus`, original `PERFORMANCE`. | not safe stochastic full-grid draws; no dense parity; no rendering conflation; `ADR-008`. |
| `T-CHUNKING` | chunked/infinite/locality; chunk sync/halo; streaming | `EXPERIMENTAL`, no current | `Golly`,`GOLDE`,`chopikus`,`Vivarium`,`gpu-io`, original. | no unbounded contract; no PRNG; no UCA perf; `ADR-008`. |
| `T-HASHLIFE-GENERAL` | apply HashLife to all UCA rules | `UNNECESSARY current`, `UNVERIFIED` | Golly/GOLDE Life-specific. | **no general HashLife**; stochastic and arbitrary state/boundary semantics incompatible. |
| `T-WASM` | compile core synchronous hot kernels to WebAssembly; linear memory; CPU fallback | `EXPERIMENTAL`, no current | `Sandspiel` MIT; `dhool` original; `sysl`; `GOLDE`; `Sandspiel`; `gpu.js`. | no fourth implementation without need; same fixtures; no PRNG change; no SAB requirement; no perf; `ADR-017`,`ADR-016`. |
| `T-NATIVE` | C/C++/Rust native extension | `EXPERIMENTAL`, no current | `DynamicGrids`, `Golly`, `CAX` external; `Sandspiel`. | no need until profile; platform/ABI; no source copy; no fourth semantics; `ADR-017`. |
| `T-NUMBA` | JIT Python loops | `EXPERIMENTAL`, no current | `Numba` external source; original. | separate implementation; normative Mulberry32 cannot use Numba RNG; no UCA PRNG change; no re-run. |
| `T-SCIPY` | `scipy.signal.convolve2d`,`scipy.ndimage`,`fftconvolve`,`convolve1d`,`convolve2d`; boundaries | `PROVEN-EXTERNAL technique`, BSD3; no UCA current | SciPy; `Lenia`; `PERFORMANCE`. | not drop-in; `dead/periodic/reflective/clamp`,custom order,stochastic,scalar,float; no added dependency recommendation; `ADR-017`. |
| `T-CUPY` | CuPy GPU NumPy | `EXPERIMENTAL`, no current | `CuPy` external original. | PRNG/float ordering; no sequential; no current; no source-copy. |
| `T-JAX` | JAX arrays, XLA, `jax.vmap`,`pmap`,`jax.random`, NCA | `PROVEN-EXTERNAL in CAX`, no UCA current; `EXPERIMENTAL separate backend` | `CAX`, original `CAX`; `PERFORMANCE`. | no bitwise promise; no sequential; no UCA PRNG; no default; no app. |
| `T-GPU-IO-FALLBACK` | WebGL1/2 GPGPU + CPU fallback + polyfills + browser tests | `PROVEN-EXTERNAL`, MIT; `EXPERIMENTAL UCA` | `amandaghassaei/gpu-io`. | no CA parity; no perf; no app; `ADR-012`. |
| `T-GPUJS-FALLBACK` | JS transpiler + CPU fallback | `PROVEN-EXTERNAL`, MIT; `EXPERIMENTAL UCA` | `gpujs/gpu.js`. | no deterministic UCA; no app. |
| `T-WEBGPU-EXTERNAL` | `navigator.gpu`,WGSL,storage buffers,workgroups,`u32/f32`,device loss,Overhang | `PROVEN-EXTERNAL examples`, no UCA current; `EXPERIMENTAL UCA` | `Vivarium`,`webgpu-cca`,`cazala`,`Ne0nWinds`,`gpu.js`,`gpu-io` planned original. | no full PRNG parity; no sequential; no silent precision; CPU fallback; `ADR-012`. |
| `T-SAB` | `SharedArrayBuffer` + `Atomics`; COOP/COEP; single writer | `UNNECESSARY default`, `EXPERIMENTAL optional`, no current | `PERFORMANCE`, `Vivarium`, originals; browser security. | not needed with transferables; if copy cost dominates + headers + proof; no SAB for current UCA. `ADR-007`. |
| `T-WORKER-POOL` | worker pool for independent simulations/sweeps vs one grid | `UNNECESSARY one grid`; `EXPERIMENTAL outer sweeps`, no current | `PERFORMANCE`, `FLAMEGPU` separate, original. | no tiling proof; no shared writes; deterministic; `ADR-007`. |
| `T-RENDER-DIRTY` | dirty rectangles, incremental rendering, viewport culling, cached layer, highDPI, `willReadFrequently`, offscreen | `EXPERIMENTAL`, no current; no perf | `PERFORMANCE`, `CAX`, `Vivarium`, originals. | rendering only, not simulation; measure; no random; `ADR-011`,`ADR-017`. |
| `T-3D-RENDER` | full3D rendering/viewer/slices | `PROVEN-EXTERNAL examples`; `EXPERIMENTAL UCA`; `UNVERIFIED UCA` | `Golly3D`,`Ready`,`NetLogo`,`MarkovJunior`,`GOLDE` packed2D slice. | current UCA2D slice; no full3D; no semantic conflation; `ADR-013`. |
| `T-RLE` | `.rle`, `.life`, `.mcell`, `.mc`, `.cells`, `.json`, `.CA`, `.morph`, `.nlogo`, etc. | `PROVEN-EXTERNAL partial`; `UNNECESSARY current UCA`; future `EXPERIMENTAL` | `Golly`, `LifeViewer`, `LifeWiki`, `GOLDE`, original. | no current UCA; schema/version/security; `ADR-014`. |
| `T-REPLAY` | deterministic replay store seed + initialization + order + model + generation; replay from initial; RNG capture; branching | `UNVERIFIED current`, `EXPERIMENTAL`, no current | `PERFORMANCE`, `FEATURE`, `Golly` timeline original. | no current PRNG/history serialization; version; `ADR-004`,`ADR-010`,`ADR-014`. |
| `T-DELTA-HISTORY` | delta history; branching; checkpoint; redo; undo | `UNNECESSARY current`; `EXPERIMENTAL future`, no current | `Golly` timeline original; `GOLDE`; `PERFORMANCE`. | current snapshot simple; no claim; no PRNG; `ADR-010`,`ADR-014`. |

---

## 3. Unverified techniques and claims

These are **not rejected on merit**, but cannot be called proven. No performance score is inferred. Original sources sometimes contradict; see `EVIDENCE_REGISTER.md`.

### Semantics / correctness

- `PYTHON-TS-SEQUENTIAL-PARITY`, `PYTHON-TS-RANDOM-PARITY`, `FULL-REFERENCE-PARITY-BEYOND-FIXTURES`.
- Python sequential stale padding vs TS re-resolve; exact source difference known, fix not assessed/implemented.
- Continuous `dead` background; periodic/reflective/clamp continuous edge; kernel normalization; sigma; float.
- `n`,`t`, `r`, `and/or/not`, `%`, nonfinite, unknown names, `pi/e`, `source/expression`, division0 output, warning, rounding, random draw count in every scalar/vector expression.
- `nonfinite JSON reject`, full `additionalProperties`, `rule.initialization` strict, `id`, `name`, `background`, `from_array`, `dtype`, `defaultSize` runtime; source vs normative conflict.
- `empty` nonzero background, `clear` background, `randomize` RNG, `reset` RNG, `fromDict` full model/RNG/dtype, `history immutable`, `step_back` RNG; known source, not “proven” full deterministic replay.
- `noise` int32 Python vs TS; `random_states`; `centered`3D; pattern3D; `from_array` state range/finite; `_apply_pattern` bounds; CLI model resolution.
- 3D centered/pattern/full parity; no full3D rendering; 3D slice selection; full3D safe rendering.
- History cap not source-clamped; no checkpoint; no PRNG restore; no redo; no immutable frozen history; no serialization proof.
- Safe expression no warning; expression `n` original error; no full sandbox edge proof; no `and()`/`or()` functions; no dynamic plugins.
- `empty` source vs docs; `docs/SEMANTICS` expression warning source mismatch; UCA package version mismatch; no app schema runtime full parity.
- `PROJECT_COMPARISON` external claims based on stale source paths/licenses; scoring not recomputed.

### Performance

- No **UCA** measurement in my audit; original local table not reproduced; no rendering FPS; no memory; no scaling; no browser; no WSL2-memory stress; no CI perf regression.
- Worker total throughput; worker raw speed; transferable always faster; recycling always safe; cancellation semantics; no-SAB always sufficient; no fallback semantic difference; no worker perf without benchmark.
- SAB speed; `COOP/COEP` no security cost; SAB cross-origin safe; `Atomics` safe CA; no proof.
- `precomputed neighbor 3-10x`, `sparse3-10x`, Web Worker `no faster but paint`, `WebGL no need`, `Canvas2D already good at cap`, cache tiling, bitpacking, SIMD speedups—**no independent UCA benchmark**.
- GPU speed; `integer exact possible` vs full UCA int32/float32/PRNG; no `fast-math`; output equality; no automatic backend; no WebGPU/WebGL1 fallback current.
- CUDA performance; `bryanoliveira` author results; `GPU-CA` canonical conflict; `CAX` independent ~8x; CAX2000x; `SIMD`25x; `Sandspiel`; `HexLife`; `gpu-io`; `GOLDE`; `Golly`; `GPU.js`; `casim`; no re-run.
- `history reduction memory`; no delta proof; no checkpoint; no sparse memory proof; no `SAB` memory comparison; no rendering memory; no hardware extrapolation.
- `HashLife` speed; no stochastic parity; no PRNG order; no unbounded output equivalence; no full UCA.
- `WASM` speed; no fourth engine; no output proof; no SAB requirement automatic.
- `SciPy/Numba/CuPy/JAX` performance; no app dependency; no normative PRNG; no output proof.
- `TesseraGrid`, `bryanoliveira`, `gerzin`, `GPU-CA`, `SIMDgameoflife`, `GOLDE`, `Golly`, `CAX`, `gpu-io`, `gpu.js`, `HexLife`, `cellarium`, `dhool`, `chopikus`, `SakanaAI`, `GPU-CA`, no independent reproduction.

### External source / license

- No source copy until canonical+commit+raw license+policy+security+contributor rights. `PROJECT_REPORTED` doesn’t prove source facts.
- `casim` actual facts; `FlowLenia` current no license; `HexLife` current canonical; `GPU-CA` actual `dcagigas`; `CAX` current source; `DynamicGrids` current source; `CellPyLib` current source; `Golly` exact SPDX/tarball; `Ready` only/or-later; `FLAMEGPU` commercial; `NetLogo` exceptions; `GPU.js`; `GOLDE`; etc. `UNVERIFIED`.
- UCA no license; no recommendation to select; no legal; no no-license external source copying; no external data/pattern license; no generated-output rights. `ADR-016`.
- Scientific proof separate from implementation source; papers not independently reviewed; no scientific validation; no PDE/full Lenia/full reaction-diffusion inference; no artificial-life claims; no epidemiological scientific validation; no NCA claims; no reversible physical CA claim.

---

## 4. Unnecessary or contrary techniques for current UCA

| Technique | Why unnecessary / contrary | Possible future condition |
|---|---|---|
| **GPU for sequential/random** | immediate order + PRNG cannot be silently parallelized; `sequential/random` scientifically different. | separate explicit contract + deterministic algorithm + full parity; not current. |
| **Reordering Mulberry32 draws / sparse stochastic shortcuts / active-set skipping random draws** | draw order normative; changes output. | versioned PRNG + fixtures + explicit semantic change. |
| **Silent precision reduction / fast-math / XLA no-promise substitution** | breaks int32/float32 `1e-6`. | separate backend output policy + tests; no silent. |
| **HashLife for all UCA** | Life-only, synchronous, sparse/unbounded, not PRNG/multistate/four-boundary contract. | separate Life backend + proof. |
| **Ring shifts** | UCA not just periodic; custom offsets + immediate updates. | narrow optimization + tests. |
| **Worker pool for one grid** | no throughput proof; ordering; shared writes. | outer independent sweeps only; one worker first. |
| **SAB default** | not needed with transferables; security headers; complexity. | only after measured copy cost + isolation + proof. |
| **OffscreenCanvas required for WebGPU** | separate concerns; current Canvas2D sufficient no perf claim. | optional rendering worker + fallback. |
| **Dirty simulation updates default** | cannot skip PRNG/neighbor changes; semantics. | proven sparse separate mode. |
| **Full dirty rendering default** | no rendering perf measured; semantics no issue but not proven. | optional rendering; current full redraw safe. |
| **Dynamic untrusted JS/Python/Lua plugins** | arbitrary code/security; no sandbox; no safe contract. | no current; safe expression + capability extension after security. |
| **Copying no-license/unknown/copyleft source into UCA** | no safe reuse; canonical conflicts; no legal. | separate authorized license/legal + source review; concept reimplement. |
| **`asynchronous_random_subset`** | reserved/rejected current. | versioned new update + PRNG semantics + tests. |
| **`asyncio`/async I/O core** | sequential/random update not async I/O; no current async scheduler. | worker wrapper not engine semantic change; `ADR-007`. |
| **Full reversible CA silently from `step_back`** | snapshots don’t inverse transform; PRNG not restored. | separate reversible mode + inverse tests. |
| **NCA as conventional UCA rule silently** | different model/state/training semantics. | separate NCA backend + no silent claims. |
| **Pattern standards without contract** | security, state/dtype, boundary, version; current UCA JSON only. | versioned serializer + tests + no untrusted code. |
| **`NETLOGO` agent model as UCA dense CA** | different abstraction; no contract. | concept evidence only. |
| **FLAMEGPU agent model as UCA GPU** | not dense CA; AGPL; no parity. | no current. |
| **`casim` Rust claim** | actual C++/Qt/OpenGL/Lua; no adoption. | not technique proven. |
| **Uncited independent performance** | no reproducible evidence. | primary source + reproduction. |
| **Using star count as quality** | no effect on correctness/license. | no. |
| **Executing untrusted candidate scripts/installing to test** | security/supply-chain; not done. | isolated authorized env + review; no current task. |

---

## 5. Proven local vs external proven vs unverified vs experimental vs unnecessary matrix

| Technical idea | Local UCA | External proven | UCA unverified | Experimental future | Unnecessary current |
|---|---|---|---|---|---|
| Normative contract | `PROVEN-LOCAL` | CAX/Ready/Golly originals separate | source/prose conflicts | no | no |
| Python+TS+reference | `PROVEN-LOCAL` | CellPyLib/JS-revca separate not cross-language | full edge parity | no | no |
| Synchronous staged output | `PROVEN-LOCAL` | DynamicGrids/gpu-io/Vivarium/GOLDE | alias proof + all rules | no | no |
| Sequential immediate | `PROVEN-LOCAL per engine` | CellPyLib/DynamicGrids/`casim` originals | Python↔TS | no | no |
| Random order + PRNG | `PROVEN-LOCAL` | Vivarium separate Mulberry32 original | restore/reorder/reset + GPU/worker | no silent; versioned | no reorder current |
| 4 boundaries + custom offsets | `PROVEN-LOCAL` | CAX/DynamicGrids/Golly not UCA | continuous edge | no | custom boundary current no |
| int32/float32 | `PROVEN-LOCAL scoped` | external not UCA | all edges + GPU | backend policy | silent precision no |
| Mulberry32 | `PROVEN-LOCAL` | Vivarium separate source | restore + GPU/WASM/worker + no silent | no silent; versioned | silent replacement no |
| Safe expression | `PROVEN-LOCAL` | `casim` Lua not safe; `Golly RuleLoader` separate | full parity + edges | no arbitrary code | dynamic untrusted no |
| Continuous Lenia | `PROVEN-LOCAL simplified` | Lenia/FlowLenia external | full Lenia/scientific + boundary parity | full Lenia separate | no silent full claim |
| History snapshot | `PROVEN-LOCAL` | Golly/GOLDE timeline separate | replay + redo + persistent | delta/checkpoint | silent `step_back` reversible no |
| Canvas2D | `PROVEN-LOCAL` | `cellarium`,`GOLDE`,`Sandspiel` separate | FPS + rendering memory | Offscreen/dirty | require GPU no |
| Dense grid + cap | `PROVEN-LOCAL` | external no contract | security + memory + rendering | no | unbounded current no |
| Double buffer synchronous | `PROVEN-LOCAL` | DynamicGrids/gpu-io/Vivarium/GOLDE | all alias + worker | no | no |
| Python padded sequential | `PROVEN-LOCAL current source` | no external merge | parity with TS | no | no |
| TS work sequential | `PROVEN-LOCAL current source` | no external merge | parity with Python | no | no |
| Module worker | not current | originals separate | UCA protocol + output + cancellation | `EXPERIMENTAL` | pool no |
| Transferables | not current | originals separate | UCA recycling + output + fallback | `EXPERIMENTAL` | no copy assumption |
| SAB | not current | originals separate | headers + proof | `EXPERIMENTAL` optional | default no |
| WebGPU | not current | Vivarium/gpu.js/originals | UCA exactness + PRNG + precision + device + fallback + perf | `EXPERIMENTAL` | sequential no |
| WebGL GPGPU | not current | gpu-io original | UCA exactness + precision + fallback + perf | `EXPERIMENTAL` | no |
| WebAssembly | not current | Sandspiel/originals | UCA output + PRNG + perf + packaging | `EXPERIMENTAL` | no silent fourth |
| SIMD/bitpacking | not current | originals separate | output + boundaries + profile | `EXPERIMENTAL narrow` | arbitrary no |
| Sparse/HashLife | not current | Golly/GOLDE/originals | UCA dense output + PRNG + boundary + proof | `EXPERIMENTAL separate` | silent no |
| 3D engine | `PROVEN-LOCAL scoped` | Ready/Golly/NetLogo separate | full parity + patterns + init | no | no4D current |
| 3D rendering | current2D slice only | external separate | UCA3D rendering + slice + edit | `EXPERIMENTAL` | silent no |
| Serialization | model+grid scoped | Golly/Ready/originals | full checkpoint + RNG + version | `EXPERIMENTAL` | no-license patterns no |
| Plugins | no dynamic | CellPyLib/DynamicGrids/originals external | safe capability + security + contract | `EXPERIMENTAL` | arbitrary no |
| Reversible CA | no general; snapshot only | CellPyLib/js-revca/GOLDE originals | no current UCA | `EXPERIMENTAL separate` | silent no |
| NCA | no current | CAX/NCAtorch originals | scientific + UCA contract | `EXPERIMENTAL separate` | conventional claim no |
| Scientific validation | no current | Ready/Lenia/FlowLenia/NetLogo originals | no proof | `RESEARCH-ONLY` | no claim |
| ADR license | no license current | external vary | maintainer choice | `UNRESOLVED` | no auto change |

---

## 6. Final classification summary

### Proven local

`PROVEN-LOCAL` entries in §1. Core green does **not** prove `P1` edge cases, runtime schema parity, 3D full parity, rendering performance, security, licensing, scientific correctness, or external adoption. `docs/SEMANTICS` intended strictness not always source behavior `P1-07`.

### Proven external

`PROVEN-EXTERNAL` entries in §2. External tests/source don’t prove UCA parity. `CAX`, `DynamicGrids`, `Golly`, `Ready`, `CellPyLib`, `GOLDE`, `js-revca`, `gpu-io`, `Vivarium`, `GPU-CA`, etc. **not source-copy safe without `ADR-016`.**

### Unverified

`UNVERIFIED` entries in §3. `UNKNOWN`, `NOT_VERIFIED`, `NOT_FOUND`, `NO_LICENSE_FOUND`, `ORIGINAL_CLAIM`, `PROJECT_REPORTED` not interchangeable. Original scoring can’t override. `P1-12`, `P0-03`, `P0-02`, `P1-07`, `P1-09`, `P1-11`, `P1-12`.

### Experimental

`EXPERIMENTAL`: worker; transferables; optional SAB; OffscreenCanvas; rendering dirty; WebGPU; WebGL; WASM; SIMD; bitpacking; sparse; chunks; HashLife separate; reversible; replay; checkpoint; delta; safe plugins; separate JAX/NCA; full3D; external projects not current. Requires explicit acceptance + no silent semantics + no perf assumption + no license. `ADR-007`,`ADR-008`,`ADR-010`,`ADR-012`,`ADR-014`,`ADR-015`,`ADR-017`.

### Unnecessary current

`UNNECESSARY current`: no current need; no ring shift; no pool one grid; no SAB default; no GPU sequential/random; no silent HashLife; no full HashLife; no dirty PRNG; no silent precision; no async random subset; no arbitrary plugins; no no-license copying; no GPU required rendering; no `empty` inference; no `cell_type`; no `boundary.background`; no `randomize resets RNG`; no `n sum`. `P0/P1/P2` corrections still required in original research, not app source.

**No technique in this document is accepted or implemented.** `ADR_PROPOSALS.md` is recommendation only; no app source changes, no license changes, no external copying, no package installation, no tests/candidate execution, no benchmark. `P1/P2/P3` ordering doesn’t claim speed.
