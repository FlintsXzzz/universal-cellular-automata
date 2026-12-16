# Architecture Deep Dive — Cellular Automata Engines Relevant to UCA Engine

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Research date:** 2026-12-01. Source-level inspection uses repository paths/symbols where verified; no source code copied. Unknown items are marked. Baseline UCA facts are from `UCA_ENGINE_BASELINE.md`.

## 1. UCA Engine reference architecture

UCA is **contract-first, model-as-data, dual independent engine**. 

- **Normative contract:** `docs/SEMANTICS.md` v1.0. Shared JSON Schema 2020-12 `shared/schemas/model.schema.json`, `initialization.json`. Model is data; no code execution from model files. Strict validation, no silent clamping, `{code,message,path}`. 
- **Contract layers:** model schema + Python validator + TS validator; `shared/` source of truth; web sync copies tested by `web/tests/library-sync.test.ts`; generated fixtures not hand-edited. 
- **Python:** `python/uca_engine/core/` `rng.py`, `grid.py`, `spec.py`, `simulation.py`; `rules/` 13 classes + `expression.py`; `neighborhoods/`; `experiments/`; `analysis/`; `visualization/`; `cli.py`. Python 3.10+, NumPy. 
- **TypeScript:** `web/src/simulation/` `types.ts`, `rng.ts`, `grid.ts`, `rules.ts`, `expression.ts`, `spec.ts`, `simulation.ts`, `statistics.ts`; React 18 strict; Vite 5. 
- **Rule abstraction:** `build_rule` registry; every rule implements `step_sync` + `cell_value` Python / `stepSync` + `cellValue` TS. `synchronous` uses `step_sync`; `sequential`/`random` use immediate-visibility scalar path. 
- **Grid:** dense contiguous row-major typed arrays; int32/float32; 1D/2D/3D; max cells `2^24`; offsets lexicographic; custom offsets; padding in Python; boundary resolve TS. 
- **Execution:** single-threaded; no worker; `web/src/workers/` empty. `synchronous`, `sequential`, `random`. No async engine. 
- **Rendering separated:** `web/src/rendering/renderer.ts`, `viewport.ts`, `palette.ts`; `renderGrid`; `Canvas.tsx`. Simulation does not depend on renderer. 
- **History:** full snapshots before step; `history_limit` default 64, configurable, no source hard cap; `step_back`; no PRNG rewind; no delta/branching. 
- **Verification:** three-way reference; `scripts/reference_impl.py`; `scripts/gen_fixtures.py`; `scripts/gen_rng_fixtures.py`; `scripts/verify.sh`; `scripts/bench.py`. 

**UCA known architecture caveats (verified source + baseline):**
- Python sequential/random updates padded array in place; boundary padding is not re-padded for every neighbor read. TS reads `work` with boundary resolution. Cross-engine `sequential`/`random` parity insufficiently tested. 
- TS continuous currently skips null boundary neighbors; Python uses padded boundary. `dead` + `continuous` parity not guaranteed. 
- `step_back` does not rewind PRNG. 
- 3D pattern placement limited; Python centered 3D only z; no x/y centering; `_apply_pattern` bounds first two axes; TS patterns only 2D. 
- `expression` parity not fully verified; known constant differences in source inspection. 
- No `LICENSE` file in checkout; no commits; no CI `.github`; no plugin registry. 

---

## 2. CellPyLib — functional pure-NumPy reference

**Canonical:** `https://github.com/lantunes/cellpylib`; license **Apache-2.0** `LICENSE.txt`; `pushed_at=2023-02-21`; archived=false; 245 stars / 39 forks on 2026-12-01. Not verified CI. 

**Source-level inspected paths:** `cellpylib/ca_functions.py`, `cellpylib/ca_functions2d.py`, `cellpylib/ctrbl_rule.py`, `cellpylib/rule_tables.py`, `cellpylib/sandpile.py`, `cellpylib/evoloop.py`, `cellpylib/hopfield_net.py`, `cellpylib/langtons_loop.py`, `cellpylib/apen.py`, `cellpylib/bien.py`, `cellpylib/entropy.py`, `tests/`. 

**Architecture:** functional evolution APIs; `evolve`, `evolve2d`; `BaseRule`; `NKSRule`, `BinaryRule`, `TotalisticRule`, `ReversibleRule`, `AsynchronousRule`; rule tables; custom callables; memoization; no strict model schema; no Mulberry32 contract; no UCA boundary set; **periodic-only** verified. Cell states k-color; 1D/2D; 3D separate `cellpylib-3d` not same project. 

**Strengths for UCA:** excellent readable NumPy reference; reversible/async concepts; entropy/mutual-information analysis; tests/golden `.ca` resources; Apache-2.0. **Weaknesses:** not normative cross-language; no PRNG draw-order contract; no strict JSON model; no web/TS; not active. **Recommendation:** study deeply; adapt concepts; do not replace UCA core. 

---

## 3. DynamicGrids.jl — type-driven Julia framework

**Canonical:** `https://github.com/cesaraustralia/DynamicGrids.jl`; default branch `dev`; raw `LICENSE.md` **MIT** verified; GitHub API `NOASSERTION`; pushed `2026-06-30`; 227 stars / 8 forks. 

**Source-level inspected paths:** `src/DynamicGrids.jl`, `src/rules.jl`, `src/maprules.jl`, `src/modifyrule.jl`, `src/boundaries.jl`, `src/grid.jl`, `src/framework.jl`, `src/interface.jl`, `src/sparseopt.jl`, `src/gpu.jl`, `src/outputs/`, `src/wrappers/`, `test/`. 

**Architecture:** `Rule` types; `applyrule`; `modifyrule`; `modifyrule!`; rule `SetCell`, `Neighbors`, etc.; wrappers `Chain`, `Combine`, `Condition`, `Set`, `Read`, `Write`, `Mask`, `Offset`, `Boundary`; `SingleCPU`, `ThreadedCPU`, `CuGPU`; `Output`; boundary `Wrap`, `Remove`, `Reflect`, `Clamp`, `Ignore`; sparse optimization; arbitrary grids; outputs array/GIF/graphic/REPL. Type-driven extensibility via Julia multiple dispatch. 

**UCA relevance:** best architectural reference for **rule wrappers**, boundary wrappers, output separation, processor selection. Not drop-in because Julia ecosystem and no UCA normative semantics. **Recommendation:** study deeply; adapt wrapper concepts in TS/Python only with explicit contract. 

---

## 4. Golly — mature sparse CA + HashLife

**Canonical source:** official Golly on **SourceForge** `https://sourceforge.net/projects/golly/`; website `https://golly.sourceforge.io/`; no GitHub mirror verified. Release `5.1` `2026-11-15` per Lane E. **License:** GPL-2.0-or-later claimed; exact stable official license URL not verified in final pass; compatible only under obligations; no copying. 

**Architecture:** `lifealgo`; `setrule`, `step`, `save`/`load`; `timeline`; `HashLife`; `bgolly` batch CLI; pattern/RLE support; Life-like, `RuleLoader`, `@RULE`, `@TABLE`, `@TREE`, `@COLORS`, `@NAMES`, `@ICONS`; multi-state; unbounded sparse; 3D `bgolly`. **Not UCA-style normative schema**; no cross-language Python+TS parity. 

**UCA relevance:** highest maturity reference for **unbounded sparse grids**, **HashLife**, **timeline**, **pattern interchange**, **rule tables**, **batch experiments**. **Recommendation:** study deeply; adapt concepts; no integration without GPL review. 

---

## 5. GollyGang/ready — scientific CA + OpenCL

**Canonical:** `https://github.com/GollyGang/ready`; **GPL-3.0-only**; release `0.11.0` `2021`; CI builds but tests not verified; C++17; OpenCL; VTK; runtime text rules; mesh CA; 3D; XML. Source-level Lane D inspection; not re-read in final. 

**UCA relevance:** scientific CA, OpenCL, runtime rule loading, mesh, visualization. **Not UCA-compatible**; license; no deterministic cross-language contract. **Recommendation:** study deeply; adapt concepts; avoid integration. 

---

## 6. CAX — JAX `perceive`/`update`

**Canonical:** `https://github.com/maxencefaldor/cax`; **MIT**; `src/cax/`; pushed `2026-11-26`; `.github/workflows/tests.yml`; oral ICLR 2025 claim. 

**Architecture:** `ComplexSystem`; `perceive` + `update`; neighborhoods Moore/von Neumann/custom; padding `CIRCULAR`, `ZERO`, `REFLECT`; Life; elementary; discrete + continuous; NCA `NCAUpdate`, `MLPUpdate`, `ResidualUpdate`; Lenia; FlowLenia; Langton ant; boids; explicit `jax.random.key`; float32; XLA; arbitrary N-dimensional. **NCA separate subcategory**, not conventional discrete CA. 

**UCA relevance:** optional JAX backend; differentiable research; not replace normative contract. **Recommendation:** study deeply; adapt concept; consider separate backend. 

---

## 7. Lenia / FlowLenia — continuous cellular automata

**Canonical Lenia:** `https://github.com/Chakazul/Lenia`; **MIT**; `pushed_at=2024-07-19`; no tests/CI verified; ancient env pins. **FlowLenia:** canonical `https://github.com/erwanplantec/FlowLenia`; **`NO_LICENSE_FOUND` / UNKNOWN** — GitHub `.license=null`, `/license` 404, raw license files 404, no README grant (2026-12-03); `maxencefaldor/FlowLenia` is 404. Do not copy FlowLenia source. (Corrects the earlier “MIT per Lane E” statement; see `CORRECTION_LOG.md` C-002.)

**Architecture:** continuous states; Gaussian ring kernel; `scipy.ndimage.shift`; wrap; boundary; `scipy`/reikna CUDA optional; Lenia statistics; FlowLenia mass conservation; JAX. UCA has a simplified `continuous` Lenia rule but not full Lenia infrastructure. **Recommendation:** use reference; adapt kernels; do not conflate with discrete UCA. 

---

## 8. Vivarium — WebGPU TypeScript toolkit

**Canonical:** `https://github.com/WonderYard/vivarium`; default `develop`; **MIT**; pushed `2026-11-14`; small. 

**Source-level inspected paths:** `lib/main.ts`, `lib/automaton/`, `lib/blueprint/`, `lib/simulation/`, `lib/webgpu/compiler.ts`, `lib/webgpu/setup.ts`, `lib/vivarium/vivarium.ts`, `lib/main.test.ts`, `lib/simulation/simulation.browser.test.ts`, `lib/webgpu/compiler.test.ts`, `lib/vivarium/vivarium.test.ts`, `docs/`, `examples/`. 

**Architecture:** WebGPU + TypeGPU; WGSL compute; data-driven `kind`/`rule`/`condition`; `u32` ids + `newIds`; double-buffered `currentState`/`nextState`; `atomic`? not verified; wrapping uniform; `@workgroup_size(8,8,1)`; workgroup overhang handling; seeded `mulberry32` in-shader `chance`; device-loss recovery; typed read/write APIs; reactive simulation. No CPU fallback. No build/test CI verified. 

**UCA relevance:** best WebGPU architecture reference. **Recommendation:** study deeply; adapt concept; do not integrate until WebGPU browser matrix + no CPU fallback decision + license review. 

---

## 9. gpu-io — WebGL GPGPU ping-pong

**Canonical:** `https://github.com/amandaghassaei/gpu-io`; **MIT**; pushed `2024-01-31`; dormant. 

**Architecture:** `GPUComposer`, `GPULayer`, `GPUProgram`; ping-pong `numBuffers=2`; typed layers `FLOAT`/`INT`, `RGBA`/`RED`; `FLOAT16` polyfill; `FLOAT32`; `WRAP`/`FILTER` polyfills; WebGL2/WebGL1; `setUniform`, `setParam`, `tick`, `render`, `read`; GLSL3→GLSL1 conversion; async `read`; headless Chrome tests + browser matrix; WebGPU planned not delivered. Not CA-specific; no CA benchmarks. 

**UCA relevance:** mature browser GPGPU library reference. **Recommendation:** study deeply; consider dependency after license + browser matrix + deterministic policy. 

---

## 10. GOLDE — C++ HashLife

**Canonical:** `https://github.com/RyanJK5/GOLDE`; **MIT**; C++23; pushed `2026-11-02`; CMake. 

**Source-level inspected paths:** `GOLAlgoLib/`, `GOLAlgoLib/include/LifeDataStructure.hpp`, `LifeAlgorithm.hpp`, `HashLife.hpp`, `HashLifeCache.hpp`, `HashQuadtree.hpp`, `LifeNode.hpp`, `LifeRule.hpp`, `Topology.hpp`, `Torus.hpp`, `Plane.hpp`, `GOLCoreLib/`, `GOLCoreLib/include/SimulationWorker.hpp`, `GOLExecutable/`. 

**Architecture:** `LifeDataStructure`/`LifeAlgorithm`/`Topology` split; canonical quadtree DAG caches `join`, `zero`, `successor`; 8x8 base case with `65536` table; exact power-of-2 + greatest-power-of-2 decomposition; torus ghost cells; `std::stop_token` cancellation; GTest/RLE; CI; single draw call packed texture; background thread. **Life-only**. 

**UCA relevance:** reimplement HashLife for Life-like subset; not general UCA rule engine. **Recommendation:** study deeply; adapt concept. 

---

## 11. bryanoliveira/cellular-automata — C++ CUDA/OpenMP dense CA

**Canonical:** `https://github.com/bryanoliveira/cellular-automata`; **MIT `LICENSE.md`**; C++17; CUDA; OpenMP; OpenGL; pushed `2023-02-20`. 

**Source-level inspected paths:** `src/automata_base_cpu.cpp`, `automata_base_cpu.hpp`, `automata_base_gpu.cu`, `automata_base_gpu.cuh`, `automata_bit_gpu.cu`, `automata_bit_gpu.cuh`, `kernels.cu`, `kernels.cuh`, `grid.cpp`, `display.cpp`, `stats.cpp`, `tests/automata_base_cpu_tests.cpp`. 

**Architecture:** dense double-buffer; CPU/GPU backends; `automata_base`; `automata_bit`; no runtime rule registry; fixed rule; no tests/CI verified. **Benchmark methodology verified:** `README`, 13500², rendering disabled/on, `Ryzen 7 3700X`, `RTX 3080`, 1000 gens, `p=0.5`, `200 MB`, `8.5 GB`; up to `627x` vs single-core; `729 gen/s` rendering-on. **Project claim, not independently reproduced.** 

**UCA relevance:** dense GPU optimization reference; not general engine. 

---

## 12. js-revca — reversible CA

**Canonical:** `https://github.com/dmishin/js-revca`; **MIT**; HTML5 + JS; pushed `2017-06-15`. Reversible Margolus block CA; `is_invertible`; pattern/rule analyzers; spaceship catcher; `margolus-cpp` MIT reference per Lane E. Not UCA-style synchronous reversible algebra. **Recommendation:** use reference; adapt concept for future reversible CA; not integrate. 

---

## 13. FLAMEGPU2 — GPU agent framework (not CA core)

**Canonical:** `https://github.com/FLAMEGPU/FLAMEGPU2`; **AGPL-3.0-only + commercial**; CUDA; C++20; Python; `v2.0.0-rc.5`; strong CI. Agent-based, not dense CA. **Recommendation:** study deeply; avoid integration due license + scope. 

---

# Cross-cutting architecture findings

1. **Contract-first wins for UCA.** Strict schema + shared fixtures + independent reference is stronger than simply using a faster engine. 
2. **Rule extension should remain data-driven.** UCA `expression` + 13 registry rules can be extended with wrappers (Chain/Combine/Condition) without arbitrary code execution. External plugins require sandboxing + contract versioning. 
3. **Separate semantics from execution.** UCA `stepSync`/`cellValue`, Python `step_sync`/`cell_value`, TS `stepSync`/`cellValue`, rendering separation match best practice. 
4. **Boundary and update order are semantic, not performance details.** Periodic/dead/reflective/clamp; synchronous/sequential/random; PRNG draw order; lexicographic offsets must remain exact. 
5. **Parallelism is only safe for `synchronous`.** `sequential`/`random` require same-order scalar execution or contract change. 
6. **Sparse/HashLife only for narrow modes.** HashLife/sparse cannot coexist with arbitrary stochastic rules + normative PRNG order without a new contract. 
7. **WebGPU requires explicit CPU fallback + determinism policy.** No silent change from Canvas2D CPU to GPU results. 
8. **Rendering separate from simulation.** Canvas2D → OffscreenCanvas/WebGPU should not affect engine parity. 

**Sources:** UCA `docs/SEMANTICS.md`, `docs/ARCHITECTURE.md`, source paths above; CellPyLib, DynamicGrids.jl, Golly, GollyGang/ready, CAX, Lenia, Vivarium, gpu-io, GOLDE, bryanoliveira/cellular-automata, js-revca, FLAMEGPU2 primary repos/docs. See `REFERENCES.md`.
