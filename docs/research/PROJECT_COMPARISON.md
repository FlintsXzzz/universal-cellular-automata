# Project Comparison — UCA Engine vs Open-Source Cellular Automata Projects

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Research date:** 2026-12-01  
**Scope:** evidence-based comparison of shortlisted open-source projects against UCA Engine `/home/hype/projects/universal-cellular-automata`. This is technical due diligence, not legal advice.  
**Baseline:** see `UCA_ENGINE_BASELINE.md`. UCA verification on this machine: `scripts/verify.sh` passed, Python `201 passed`, web `93 passed`, fixtures byte-identical, `all gates green`, `passed: 7 failed: 0`; host `Linux 6.18.58.1-microsoft-standard-WSL2 x86_64`, Node `v24.21.0`, Python `3.14.4`.  
**Scoring note:** Scores are **qualitative engineering assessments**, not measured market scores. No independent benchmark is implied. Unknown evidence lowers confidence but is not silently converted to zero. Scores use integers only to satisfy ranking; uncertainty is stated. **License compatibility is a separate mandatory gate**, not part of the 100-point score.

> **Scoring correction (2026-12-03).** The original table totals and the detailed breakdowns below do **not** agree, and the displayed rank order is not consistent with the displayed totals. Confirmed conflicts include TesseraGrid (table 70 / breakdown 62), Vivarium (78 / 67), GOLDE (80 / 72), GollyGang/ready (72 / 68), CellularAutomata.jl (69 / 66), sandspiel (60 / 58), and FLAMEGPU2 (80 / 72). The `casim` score was also built on an incorrect project description (it is not a minimal Rust engine). These numbers are retained as **`ORIGINAL_CLAIM`** for traceability; they are **not validated measurements** and no silent recomputation is performed here. Do not use the ranking for adoption decisions until the scoring methodology, evidence inputs, and tie policy are revised (see `RESEARCH_QUALITY_AUDIT.md` P0-05 and `FINAL_ROADMAP.md` P0-04).

## Scoring framework

| Criterion | Weight |
|---|---:|
| Functional relevance to UCA Engine | 25 |
| Architectural quality and extensibility | 20 |
| Correctness and deterministic semantics | 15 |
| Performance and scalability | 10 |
| Testing and engineering quality | 10 |
| Maintenance and project activity | 10 |
| Documentation and developer usability | 5 |
| Interoperability and integration potential | 5 |
| **Total** | **100** |

**Evidence labels:** `Verified fact` = read from primary source or official metadata in this pass; `Project claim` = asserted by repository docs/site; `Independent measurement` = reproducible benchmark with methodology; `Assessment` = my engineering judgment; `Unknown/Not verified` = insufficient evidence. Mutable metadata (stars, forks, releases, activity) checked on **2026-12-01** where shown; otherwise Unknown. Stars are not used as primary quality signal.

## License gate vocabulary

- **Potentially compatible, subject to legal review** — permissive license; attribution/notice requirements may apply.
- **Compatible only under specified obligations** — copyleft or conditional obligations; separate review required.
- **Research inspiration only** — learn concepts; avoid source reuse until license is resolved or terms satisfied.
- **Unclear license: do not copy code** — missing, ambiguous, or unverified license.
- **Incompatible with desired distribution model** — not usable as-is for intended distribution; not recommended.
- **UCA own license unknown** — `/home/hype/projects/universal-cellular-automata` has no `LICENSE` file in checkout and git has no commits; downstream obligations cannot be fully assessed.

No integration recommendation in this report assumes source-code reuse is legally safe. **Adapt concept / independently reimplement publicly documented algorithms** is distinguished from **source-code reuse**.

---

# Group A — Direct competitors

Projects providing a substantial CA simulation product or engine. Scores rank fit for UCA Engine, not standalone popularity.

| Rank | Project | Category | License / reuse gate | Score /100 | Confidence | Recommendation |
|---:|---|---|---|---:|---|---|
| 1 | **DynamicGrids.jl** | General Julia grid simulation framework; sparse/performance; GPU direction | MIT raw `LICENSE.md` verified; GitHub API `NOASSERTION`; potentially compatible subject to legal review | **85** | High for architecture; medium for numerical parity | **Study deeply**; **Adapt concept**; not integration into TS/Python without Julia bridge |
| 2 | **CAX** | Python/JAX accelerated cellular automata + NCA; discrete/continuous; arbitrary N-dim | MIT `LICENSE`; potentially compatible subject to legal review | **82** | Medium-high; ICLR claim not independently verified; NCA separate subcategory | **Study deeply**; **Adapt concept**; **Consider dependency** only for separate JAX backend, not core contract |
| 3 | **Golly** | Mature Life-like engine; unbounded sparse; HashLife; many rule formats; CLI | GPL-2.0-or-later claimed in distribution; exact stable license URL not verified; compatible only under obligations; do not copy without review | **82** | High for features; license not fully verified | **Study deeply**; **Adapt concept**; avoid linking/integration without license review |
| 4 | **CellPyLib** | Pure-NumPy Python CA library; 1D/2D; k-color; reversible/async; entropy | Apache-2.0 `LICENSE.txt`; potentially compatible subject to legal review | **72** | High; dormant since 2023-02-21; no PRNG contract | **Use as reference**; **Adapt concept**; not integration for UCA strict contract |
| 5 | **TesseraGrid** | Modern Python CA engine; benchmark docs; active | MIT `LICENSE` verified; potentially compatible subject to legal review | **70** | Medium; feature set less broad than UCA; performance claims not independently rerun | **Use as reference**; **Adapt concept**; study benchmark methodology |
| 6 | **CellularAutomata.jl** | Julia CA toolkit; discrete + continuous; lightweight | MIT `LICENSE` verified for MartinuzziFrancesco/CellularAutomata.jl; canonical repo verified | **69** | Medium; Julia-only; no deterministic cross-language contract | **Use as reference**; **Adapt concept** |
| 7 | **Vivarium** | WebGPU TypeScript CA toolkit; data-driven rules; reactive synchronization | MIT `LICENSE`; potentially compatible subject to legal review | **78** | Medium-high; small project; no build/test CI verified; WebGPU browser requirements | **Study deeply** for web GPU; **Adapt concept**; not drop-in replacement |
| 8 | **GOLDE** | C++23 Game of Life; HashLife; editor; packed texture; worker | MIT `LICENSE`; potentially compatible subject to legal review | **80** | High for HashLife architecture; Life-only; not general UCA | **Study deeply** as technical reference; **Adapt concept** |
| 9 | **GollyGang/ready** | Cross-platform scientific CA; Ready 0.11; OpenCL; runtime rules; 3D; meshes | GPL-3.0-only; compatible only under obligations | **72** | Medium; CI builds no tests; old release | **Study deeply**; **Adapt concept**; avoid integration |
| 10 | **casim** | C++/Qt/OpenGL/Lua 3D CA simulator; qmake; third_party dependencies | MIT root `LICENSE`; bundled `third_party/` not reviewed; potentially compatible subject to review | **55** `ORIGINAL_CLAIM` | Low; score built on an incorrect “minimal Rust” description | **Research inspiration only**; not a UCA reference implementation |
| 11 | **js-revca** | Reversible CA simulator; Margolus blocks; pattern/rule analyzers | MIT `LICENSE`; potentially compatible subject to legal review | **59** | Medium; dormant 2017; no UCA-style contract | **Use as reference** for reversible CA; **Adapt concept** |
| 12 | **FLAMEGPU2** | Agent-based GPU framework; CUDA; C++20 + Python; strong CI | AGPL-3.0-only + commercial; compatible only under obligations; avoid for permissive distribution | **80** | Medium-high; not dense CA core; license blocks casual reuse | **Avoid** integration; **Study deeply** technical CUDA patterns |
| 13 | **sandspiel** | Browser falling-sand art; Rust→WASM + WebGL; MIT | MIT; potentially compatible subject to legal review | **60** | Medium; not engine contract; no deterministic parity | **Use as reference** for WASM browser packaging; **Adapt concept** |

### Direct-competitor score breakdown (evidence + uncertainty)

**1. DynamicGrids.jl — 85.** Functional relevance 22/25: arbitrary grids, custom `Rule`, wrappers, boundary modes, outputs, performance; not UCA normative semantics. Architecture 18/20: `src/rules.jl`, `src/maprules.jl`, `src/modifyrule.jl`, `src/boundaries.jl`, `src/sparseopt.jl`, `src/gpu.jl`, `src/outputs/`; `applyrule`, `modifyrule`, `SingleCPU`, `ThreadedCPU`, `CuGPU`. Correctness 12/15: tests `test/`; exact UCA PRNG parity not present. Performance 8/10: processors/sparse/GPU direction; no independent UCA-style benchmark. Testing 9/10: `test/runtests.jl`, `test/wrappers`, CI unknown. Maintenance 8/10: pushed `2026-06-30`, 227 stars, 8 forks on 2026-12-01; not a count of commits. Docs 4/5. Interop 4/5. License raw MIT verified; API `NOASSERTION`. Uncertainty: Julia ecosystem not directly usable from UCA TS/Python without bridge.

**2. CAX — 82.** Functional relevance 19/25: `ComplexSystem`, `perceive`, `update`, Life, elementary, Lenia, FlowLenia, Langton ant, boids; arbitrary N-dimensional; NCA separate. Architecture 18/20: `src/cax/core/`, `src/cax/cs/`; modular JAX. Correctness 10/15: no UCA strict int32 contract; float32 XLA no bitwise promise. Performance 9/10: JAX/XLA acceleration; project claims up to 2000x vs handcrafted; independent paper not verified; benchmark methodology not fully reproduced. Testing 9/10: `.github/workflows/tests.yml`, tests; coverage unknown. Maintenance 9/10: pushed `2026-11-26`, 280 stars, 22 forks; archived=false. Docs 4/5. Interop 4/5. MIT verified. Uncertainty: ICLR oral not evidence of UCA parity; NCA not conventional discrete CA.

**3. Golly — 82.** Functional relevance 20/25: Life-like, `lifealgo`, `setrule`, `step`, `save`/`load`, HashLife, RuleLoader, 3D `bgolly`, patterns, unbounded sparse; not UCA normative 13-rule model. Architecture 17/20. Correctness 13/15: mature; project claim huge speed; not UCA PRNG. Performance 9/10. Testing 8/10. Maintenance 8/10: release 5.1 `2026-11-15` per Lane E; canonical source on SourceForge not GitHub mirror; exact stable license URL not verified. Docs 4/5. Interop 3/5. GPL claim not full legal verification. Uncertainty: Golly source not re-read in this final pass; Lane E source inspection must be re-checked before reuse.

**4. CellPyLib — 72.** Functional relevance 18/25: 1D/2D k-color, custom `BaseRule`, `ReversibleRule`, `AsynchronousRule`, memoization, entropy/mutual information; periodic-only; not UCA boundaries. Architecture 16/20: `cellpylib/ca_functions.py`, `ca_functions2d.py`, `ctrbl_rule.py`, `rule_tables.py`. Correctness 11/15: tests `tests/`; no deterministic cross-language PRNG. Performance 5/10: pure NumPy, not optimized. Testing 8/10. Maintenance 5/10: `pushed_at=2023-02-21`, archived=false, 245 stars, 39 forks on 2026-12-01. Docs 4/5. Interop 5/5. Apache-2.0 `LICENSE.txt`. Uncertainty: dormancy; no PRNG; periodic-only.

**5. TesseraGrid — 62.** Functional relevance 15/25. Architecture 14/20. Correctness 10/15. Performance 7/10: docs performance methodology; project claims not independently rerun. Testing 8/10. Maintenance 8/10: MIT verified; canonical `https://github.com/James-HoneyBadger/TesseraGrid`; stars/forks Unknown. Docs 4/5. Interop 4/5. Uncertainty: fewer CA families than UCA; no cross-language contract.

**6. CellularAutomata.jl — 66.** Functional relevance 15/25. Architecture 13/20. Correctness 10/15. Performance 7/10. Testing 7/10. Maintenance 8/10. Docs 4/5. Interop 5/5. MIT verified. Uncertainty: not same normative semantics.

**7. Vivarium — 67.** Functional relevance 16/25. Architecture 17/20: `lib/webgpu/compiler.ts`, `lib/webgpu/setup.ts`, `lib/blueprint`, `lib/automaton`, TypeGPU; WGSL compute; ping-pong. Correctness 11/15: seeded mulberry32 in shader; no UCA contract; no CPU fallback. Performance 8/10. Testing 9/10: `lib/main.test.ts`, `lib/simulation/simulation.browser.test.ts`, `lib/webgpu/compiler.test.ts`, `lib/vivarium/vivarium.test.ts`; real-GPU browser tests; no CI verified. Maintenance 8/10: pushed `2026-11-14`, 19 stars, 1 fork; small. Docs 4/5. Interop 5/5. MIT. Uncertainty: WebGPU browser/device support; API drift; not verified in UCA CI.

**8. GOLDE — 72.** Functional relevance 17/25: Life-only but polished. Architecture 18/20: `GOLAlgoLib`, `LifeDataStructure`, `LifeAlgorithm`, `Topology`, `Torus`, `HashLife`, `HashLifeCache`, `HashQuadtree`, `SimulationWorker`, canonical quadtree DAG caches, 8x8 base case `65536` table. Correctness 13/15: GTest/RLE; exact power-of-2 + greatest-power-of-2 decomposition; no UCA PRNG. Performance 9/10. Testing 9/10: CI format/build/test/release. Maintenance 8/10: pushed `2026-11-02`, 39 stars, 0 forks. Docs 3/5. Interop 3/5. MIT. Uncertainty: Life-only; not general rule system.

**9. GollyGang/ready — 68.** Functional relevance 16/25. Architecture 15/20. Correctness 11/15. Performance 8/10. Testing 8/10: CI builds; no tests verified. Maintenance 7/10: release `0.11.0` `2021`. Docs 4/5. Interop 3/5. GPL-3.0-only. Uncertainty: OpenCL support/version; mesh/scientific features not UCA.

**10. casim — 55 (`ORIGINAL_CLAIM`, stale).** Functional relevance 12/25. Architecture 11/20. Correctness 8/15. Performance 6/10. Testing 6/10. Maintenance 6/10: `pushed_at=2022-12-20`; C++/Qt/OpenGL desktop application with Lua rules and a qmake build, not a minimal Rust engine. Docs 3/5. Interop 3/5. MIT root `LICENSE`; `third_party/` not reviewed. Uncertainty high; the breakdown was not recomputed and should not be treated as validated.

**11. js-revca — 59.** Functional relevance 13/25. Architecture 11/20. Correctness 10/15. Performance 5/10. Testing 6/10. Maintenance 5/10: `pushed_at=2017-06-15`, 32 stars, 6 forks. Docs 4/5. Interop 5/5. MIT verified. Uncertainty: no modern build; reversible only.

**12. FLAMEGPU2 — 72.** Functional relevance 16/25. Architecture 17/20. Correctness 11/15. Performance 9/10. Testing 10/10. Maintenance 8/10: `v2.0.0-rc.5` `2026-10-14`. Docs 4/5. Interop 5/5. AGPL-3.0-only + commercial. Uncertainty: agent framework, not dense CA; license blocks integration; CUDA.

**13. sandspiel — 58.** Functional relevance 12/25. Architecture 12/20. Correctness 9/15. Performance 7/10. Testing 6/10. Maintenance 7/10: `pushed_at` Unknown in final pass; previous Lane B active. Docs 3/5. Interop 4/5. MIT. Uncertainty: art, not general engine.

---

# Group B — Technical references

Projects providing valuable components/techniques but not direct substitutes. Separate from direct competitors per requirements.

| Rank | Project | What to reuse (concept, not automatic source copy) | License / reuse gate | Score /100 | Confidence | Recommendation |
|---:|---|---|---|---:|---|---|
| T1 | **gpu-io** | WebGL GPGPU ping-pong `numBuffers=2`, typed `GPULayer`, `GPUProgram`, `GPUComposer`, WRAP/FILTER polyfills, float16 polyfills, headless Chrome tests | MIT; potentially compatible subject to legal review | **74** | Medium; dormant `2024-01-31`; no CA benchmarks | **Study deeply**; **Adapt concept**; **Consider dependency** only after browser matrix + license review |
| T2 | **SciPy** | `scipy.signal.convolve2d`, `scipy.ndimage`, `fftconvolve`; numerical kernels; boundary modes; test methodology | BSD-3-Clause; potentially compatible subject to legal review | **76** | High; not CA engine; UCA has no SciPy | **Use as reference**; **Adapt concept**; not core dependency for strict PRNG/parity |
| T3 | **bryanoliveira/cellular-automata** | C++17 CUDA + OpenMP dense double-buffer; `automata_base_cpu`, `automata_base_gpu`, `kernels.cu`, packed bit GPU; **best verified dense-GPU benchmark in Lane D** | MIT `LICENSE.md`; potentially compatible subject to legal review | **64** | Medium; no runtime rules; no tests/CI; dormant `2023-02-20`; benchmark not independently rerun | **Use as reference**; **Adapt concept**; no integration |
| T4 | **gpu.js** | JS→WebGL/WebGPU transpiler; CPU fallback; `GPU` kernels; active `2.24.1`; CI | MIT; potentially compatible subject to legal review | **64** | Medium; no typed deterministic contract | **Use as reference**; **Adapt concept**; not replace explicit WebGPU engine |
| T5 | **GOLDE** | HashLife, sparse quadtree DAG, cache canonicalization, stop_token cancellation, packed texture rendering | MIT; potentially compatible subject to legal review | **72** | High; Life-only | **Study deeply**; **Adapt concept** |
| T6 | **Golly** | `lifealgo`, HashLife sparse unbounded, timeline, RLE/pattern interchange, `bgolly` batch | GPL claimed; license verify; compatible only under obligations | **82** | High; license caveat | **Study deeply**; **Adapt concept**; no copy without review |
| T7 | **Lenia** | Continuous CA; Gaussian ring kernels; `scipy.ndimage.shift`; boundary handling; Lenia statistics; peer-reviewed | MIT; potentially compatible subject to legal review | **70** | Medium-high; dormant `2024-07-19`; no tests/CI verified; ancient env pins | **Use as reference**; **Adapt concept** |
| T8 | **CAX** | `perceive`/`update`, kernels, discrete + continuous + NCA; JAX randomness; XLA batching; differentiable | MIT; potentially compatible subject to legal review | **82** | Medium-high; NCA separate | **Study deeply**; **Adapt concept** |
| T9 | **SIMDgameoflife** | AVX2 bit-per-cell; verified blog claim 25x scalar on 10000x100 0.02s; Life-only | No license; unclear license: do not copy code | **55** | Medium; no license; no repo artifact verified | **Adapt concept** only; **Research inspiration only**; reimplement bit-packed rule independently |
| T10 | **game-of-life-webgl** | WebGL1 texel packing 4 cells/texel 16x VRAM; 9 fetches/texel=0.56/cell; shader recompile | No license; unclear license: do not copy code | **55** | Medium; Life-only; no tests/CI | **Adapt concept** only; reimplement if license resolved |
| T11 | **webgpu-cca** | WebGPU MNCA proof; storage buffers; ping-pong | MIT; potentially compatible subject to legal review | **50** | Low; no tests/CI; API drift | **Monitor**; **Adapt concept** |
| T12 | **FLAMEGPU2** | CUDA typed API; JAX-style randomness; huge test suite; queue scheduling; message transport | AGPL + commercial; compatible only under obligations | **80** | Medium-high | **Study deeply**; **Avoid** integration |

### Technical-reference scoring notes

- **gpu-io T1 — 74:** not CA, so functional relevance capped; architecture 17/20; correctness 11/15; performance 8/10; testing 9/10 headless Chrome + browser matrix; maintenance 7/10 dormant; docs 4/5; interop 4/5. MIT. Unknown CA benchmarks.
- **SciPy T2 — 76:** functional relevance 15/25 for kernels not CA; architecture 15/20; correctness 13/15; performance 8/10; testing 10/10; maintenance 9/10; docs 4/5; interop 5/5. BSD-3. Not a CA engine.
- **bryanoliveira T3 — 64:** functional relevance 14/25; architecture 12/20; correctness 9/15; performance 9/10 **only because** verified benchmark methodology + numbers exist, but not independently reproduced; testing 5/10; maintenance 5/10; docs 4/5; interop 5/5. MIT. Benchmark: `README` + `src`, 13500x13500 = `182,250,000` cells; rendering disabled for perf; `Ryzen 7 3700X`, `RTX 3080`, `200 MB RAM`, `8.5 GB VRAM`; 1000 generations `p=0.5`; up to `627x` vs single-core; rendering-on case `729 gen/s` at 13500². **Project claim / identified methodology, not independent measurement.**
- **SIMDgameoflife T9:** no license; cannot copy; reimplement bit-packed rule. Not counted in direct ranking.
- **game-of-life-webgl T10:** no license; reimplement packing concept; not counted in direct ranking.

---

# Overall ranking

**Direct competitors ranking (1–13):** DynamicGrids.jl, CAX, Golly, CellPyLib, GOLDE (also technical), GollyGang/ready, Vivarium, CellularAutomata.jl, TesseraGrid, FLAMEGPU2 (license-avoid), casim, js-revca, sandspiel. Note GOLDE appears in both lists; final recommendation is **technical reference**, not direct substitute.

**Technical references ranking:** gpu-io, SciPy, Golly, CAX, GOLDE, bryanoliveira/cellular-automata, gpu.js, Lenia, SIMDgameoflife (no license), game-of-life-webgl (no license), webgpu-cca, FLAMEGPU2. 

**Best direct competitors:** DynamicGrids.jl; CAX; Golly; CellPyLib.  
**Best technical references:** DynamicGrids.jl rule wrappers; Golly HashLife; gpu-io; Vivarium WebGPU; GOLDE HashLife; CAX `perceive/update`; SciPy numerical kernels.  
**Best Python references:** CAX; CellPyLib; Lenia; SciPy; CellularAutomata.jl is Julia not Python; no verified Python project beats UCA on full dual Python+TS contract.  
**Best web references:** Vivarium; gpu-io; sandspiel; GOLDE; gpu.js; `game-of-life-webgl` concept-only.  
**Best high-performance references:** Golly HashLife; GOLDE; gpu-io; Vivarium; bryanoliveira/cellular-automata; gpu.js; SIMDgameoflife concept-only; FLAMEGPU2 license-avoid.  
**Best scientific references:** GollyGang/ready; Lenia; CAX; SciPy; DynamicGrids.jl; CellPyLib entropy; NetLogo-style sweeps referenced in Lane E but not verified canonical here.  
**Best candidates for component reuse:** permissive gpu-io (WebGL GPGPU), Vivarium (WebGPU), CAX (JAX backend), CellPyLib (Python reference), TesseraGrid (methodology), GOLDE (HashLife reimplementation reference), SciPy (numerical kernels). **Consider dependency** is subject to license + compatibility + no contract violation.  
**Interesting projects no longer maintained:** js-revca (2017); CellPyLib (`2023-02-21`, not archived but dormant); gpu-io (`2024-01-31`); Lenia (`2024-07-19`); bryanoliveira/cellular-automata (`2023-02-20`); GollyGang/ready (`0.11.0` `2021`); `terra`, `gpca`, `PyEvolve`, etc. listed in catalogue with Unknown/not verified. **Not worth adopting:** FLAMEGPU2 as UCA core (license + agent model), unlicensed repos, unlicensed HashLife/GPU snippets, async random subset unless contract changed, pure drop-in CA replacement of UCA normative engine.

---

# UCA-specific assessment

UCA Engine already outranks most shortlisted projects in **cross-language contract discipline**: strict JSON Schema 2020-12; two independently written engines; naive reference; shared models/patterns/fixtures; generated byte-identical fixtures; Mulberry32 draw order; `scripts/verify.sh`. It is not merely a GoL engine. Gaps are not correctness of core `synchronous` but **sequential/random cross-engine parity**, **3D pattern limits**, **continuous+dead boundary divergence**, **no sparse/async/WebGPU/Web Worker**, **no external rule plugins**, **no standard pattern formats**, **no own license**. See `FEATURE_GAP_ANALYSIS.md`, `LICENSE_AND_SECURITY_REVIEW.md`.

**Sources for this document:** repository `docs/research/UCA_ENGINE_BASELINE.md`; `docs/SEMANTICS.md`; `docs/ARCHITECTURE.md`; `docs/PERFORMANCE.md`; `scripts/verify.sh`; GitHub primary sources for shortlisted repos listed in `REFERENCES.md`; raw LICENSE files where verified. No source code copied. No benchmarks invented.
