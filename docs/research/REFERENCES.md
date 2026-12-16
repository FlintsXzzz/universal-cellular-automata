# References

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

## Scope and conventions

This bibliography supports `docs/research/`. Sources are **primary** where possible: official repositories, source files, release metadata, licenses, package metadata, documentation, papers, and project benchmark reports. No secondary list is used as a substitute for primary evidence.

- **Snapshot date:** 2026-12-01.
- **No fabrication:** unknown facts are not assigned values.
- **Unknown / Not verified:** not found in inspected source, not independently tested, or not established.
- **Project-reported:** author/publisher claim, not independently reproduced by this research.
- **Verified locally:** UCA command run in this checkout on Linux WSL2 x86_64, Node v24.21.0, Python 3.14.4.
- **External source inspection:** read-only inspection; no untrusted scripts were executed and no candidate packages were installed.
- **WSL2 8GB constraint:** external large-GPU results are context only, not UCA claims.

---

# 1. UCA repository

Repository root: `/home/hype/projects/universal-cellular-automata`.

## 1.1 Local source files

- `README.md`
- `CHANGELOG.md`
- `docs/SEMANTICS.md`
- `docs/ARCHITECTURE.md`
- `docs/PROJECT_SPEC.md`
- `docs/TECH_STACK.md`
- `docs/PERFORMANCE.md`
- `docs/ROADMAP.md`
- `docs/AUDIT_REPORT.md`
- `docs/DELIVERY_REPORT.md`
- `python/pyproject.toml`
- `python/uca_engine/core/rng.py`
- `python/uca_engine/core/grid.py`
- `python/uca_engine/core/spec.py`
- `python/uca_engine/core/simulation.py`
- `python/uca_engine/rules/`
- `python/uca_engine/rules/expression.py`
- `python/uca_engine/cli.py`
- `python/tests/`
- `web/package.json`
- `web/src/simulation/types.ts`
- `web/src/simulation/rng.ts`
- `web/src/simulation/grid.ts`
- `web/src/simulation/rules.ts`
- `web/src/simulation/expression.ts`
- `web/src/simulation/spec.ts`
- `web/src/simulation/simulation.ts`
- `web/src/simulation/statistics.ts`
- `web/src/rendering/renderer.ts`
- `web/src/rendering/palette.ts`
- `web/src/rendering/viewport.ts`
- `web/src/workers/`
- `web/src/components/`
- `web/tests/`
- `scripts/reference_impl.py`
- `scripts/gen_fixtures.py`
- `scripts/gen_rng_fixtures.py`
- `scripts/verify.sh`
- `scripts/bench.py`
- `shared/schemas/model.schema.json`
- `shared/models/`
- `shared/patterns/`
- `shared/fixtures/`

## 1.2 Local verification evidence

**Verified locally, 2026-12-01:**

```bash
scripts/verify.sh
```

Result:

```text
PASS all gates green
```

Environment:

```text
Linux WSL2
x86_64
Node v24.21.0
Python 3.14.4
```

Observed gates:

1. Python pytest: **201 passed**
2. model validation for shared models
3. 9-pattern check: `patterns ok (9 patterns)`
4. fixture regeneration comparison; generated files not changed in content
5. TypeScript typecheck
6. Vitest: **93 passed; 11 test files**
7. Vite build

UCA performance command source:

```bash
cd /repo
python/.venv/bin/python scripts/bench.py
```

## 1.3 UCA performance source

**Verified local source + `docs/PERFORMANCE.md`.**

Command reported:

```bash
python/.venv/bin/python scripts/bench.py
```

Environment:

```text
Linux x86_64
Python 3.14.4
NumPy 2.5.5
no GPU
```

Method:

- 3 warmup steps
- timed mean step time
- milliseconds per step
- steps/sec
- cell updates/sec
- p95
- optional population check

Measured table is reproduced in `PERFORMANCE_TECHNIQUES.md`.

---

# 2. Cellular automata engines and libraries

## 2.1 CellPyLib

**Canonical repo:** https://github.com/lantunes/cellpylib  
**Official docs:** https://cellpylib.org/  
**License verified:** **Apache-2.0** (`LICENSE.txt`)  
**Snapshot:** 2026-12-01

Source inspected:

- `cellpylib/ca_functions.py`
- `cellpylib/rules.py`
- `cellpylib/apen.py`
- `cellpylib/ctrbl_rule.py`
- `cellpylib/evolving_ca.py`
- `cellpylib/langtons_loop.py`
- `cellpylib/nks_rule.py`
- tests directory
- docs directory

Notable source facts:

- functional `evolve` / `evolve2d`
- `BaseRule`
- `NKSRule`
- `BinaryRule`
- `TotalisticRule`
- `ReversibleRule`
- `AsynchronousRule`
- periodic-only boundaries
- no core PRNG dependency
- dormant release posture

Project-reported/not independently reproduced:

- project speed notes
- usage popularity

---

## 2.2 CellPyLib JAX CAX

**Canonical repo:** https://github.com/maxencefaldor/cax  
**Project name:** **CAX**  
**License verified:** **MIT**  
**Snapshot:** 2026-12-01

Source inspected:

- `src/cax/core/cs.py`
- `src/cax/nn/dynamics.py`
- `src/cax/core/perceive.py`
- `src/cax/core/update.py`
- `src/cax/utils/render.py`
- `src/cax/systems/lenia/`
- `src/cax/systems/boids/`
- `src/cax/systems/particle_lenia/`
- `src/cax/systems/particle_life/`
- `src/cax/systems/elasticity/`
- `src/cax/systems/reaction_diffusion/`
- `src/cax/systems/nca/`
- `examples/`
- `tests/`

Notable source facts:

- JAX/Flax `ComplexSystem`
- `perceive` / `update`
- arbitrary N-dimensional grids
- `CIRCULAR`, `ZERO`, `REFLECT`
- Life `B/S` rule parsing
- elementary CA
- discrete + continuous states
- stochastic systems using `jax.random.key`
- float32 / XLA style
- no documented UCA-style normative contract

Project-reported claims not independently reproduced:

- up to **2000x** speedup
- ICLR paper relationship
- performance numbers

---

## 2.3 DynamicGrids.jl

**Canonical repo:** https://github.com/cesaraustralia/DynamicGrids.jl  
**License source:** raw `LICENSE.md` in repository  
**License content verified:** **MIT**  
**GitHub license API note:** `NOASSERTION` was observed; raw license text verified.  
**Snapshot:** 2026-12-01

Source inspected:

- `src/core.jl`
- `src/rules.jl`
- `src/rulesets.jl`
- `src/grids.jl`
- `src/outputs/`
- `src/processors.jl`
- `src/wrappers.jl`
- `src/boundaries.jl`
- `src/neighborhoods.jl`
- `src/rng.jl`
- `src/sparse.jl`
- `src/simulationdata.jl`
- `src/generator.jl`
- `src/adaptive.jl`
- `test/`

Notable source facts:

- `Rule`
- `applyrule`
- `modifyrule`
- `Ruleset`
- `SetCell`, `SetGrid`, `SetNeighbors`, `Combine`
- `Chain`, `Sequence`, `Repeat`, `Cycle`
- `Buffer`, `Copy`, `Overflow`, `DoubleBuffer`, `UpdateCopy`
- `SingleCPU`, `ThreadedCPU`, `CuGPU`
- output and history systems
- `Wrap`, `Remove`, `Reflect`
- `Wrapping`, `RemoveOverflow`, `ReflectOverflow`
- type-parameterized `Grid`
- sparse handling
- no UCA normative cross-language contract

No performance result was independently reproduced.

---

## 2.4 Golly

**Canonical project:** https://sourceforge.net/projects/golly/  
**Source repository links:** https://golly.sourceforge.io/  
**License:** **GPL-2.0-or-later**  
**SourceForge tarball license evidence:** `COPYING`  
**Stable SPDX metadata:** Not verified  
**Snapshot:** 2026-12-01

Source inspected:

- `gollybase/lifealgo.{h,cpp}`
- `gollybase/hlifealgo.{h,cpp}`
- `gollybase/ghashbase.{h,cpp}`
- `gollybase/qlifealgo.{h,cpp}`
- `gollybase/ruletable_algo.{h,cpp}`
- `gollybase/ruleloaderalgo.{h,cpp}`
- `gollybase/ghashdraw.cpp`
- `gollybase/bgolly.cpp`
- `Help/formats.html`
- `Help/lua.html`
- `docs/`
- source tarball release metadata

Notable source facts:

- `lifealgo` abstraction
- `setrule`, `step`, `draw`, clipboard, pattern I/O
- HashLife `hlifealgo`
- sparse unbounded cells
- multi-algorithm architecture
- 256-state support in rule-table modes
- `RuleLoader`
- `bgolly` headless commands
- timeline/base-step controls

Project-reported:

- Golly release **5.1** dated **2026-11-15** in inspected source tarball metadata
- massive generation-count claims
- approx **1e30** generation claim in docs

Not independently reproduced.

**Not confirmed canonical GitHub repo** `GollyGang/golly`. Do not cite it.

---

## 2.5 Golly Ready / ready

**Canonical repo:** https://github.com/GollyGang/ready  
**Project name:** **Ready**  
**License verified:** **GPL-3.0-only**  
**Snapshot:** 2026-12-01

Source inspected:

- `README.md`
- `LICENSE`
- `Source/OpenCL*`
- `Source/ReactionDiffusion*`
- `Source/Rule*`
- `Source/Mesh*`
- `src/`
- `resources/`
- `docs/`

Notable source facts:

- continuous + discrete CA
- reaction-diffusion / PDE
- 3D + mesh CA
- OpenCL GPU acceleration
- VTK rendering
- runtime rule definitions
- XML model loading
- CPU fallback
- release **0.11.0** observed
- CI builds observed; no functional test suite established

Citation:

- Ready project credits a **Nature 2009** article by A. Munafo, `"Stable localized moving patterns in the 2-D Gray-Scott model"`.  
  https://www.nature.com/articles/nphys1227  
  **Not independently reviewed.**

---

## 2.6 FLAME GPU 2

**Canonical repo:** https://github.com/FLAMEGPU/FLAMEGPU2  
**License verified:** **AGPL-3.0-only + commercial license option**  
**Snapshot:** 2026-12-01

Source inspected:

- `LICENSE.md`
- `README.md`
- `src/flamegpu/simulation/`
- `src/flamegpu/model/`
- `src/flamegpu/runtime/`
- `src/flamegpu/execution/`
- `src/flamegpu/simulation/detail/CUDASimulation.cu`
- `include/flamegpu/`
- Python bindings and tests

Notable source facts:

- agent-based modeling, not a dense CA engine
- CUDA + C++20 + Python
- strong CI/test infrastructure
- release observed **v2.0.0-rc.5**

Recommendation: **avoid for permissive UCA core.**

---

## 2.7 Lenia

**Canonical repo:** https://github.com/Chakazul/Lenia  
**Project:** **Lenia**  
**License verified:** **MIT**  
**Snapshot:** 2026-12-01

Source inspected:

- `Lenia.py`
- `Python/Lenia.py`
- `C++/`
- `CUDA/`
- `Docs/`
- paper references

Notable source facts:

- continuous-state CA
- smooth kernel + growth function
- scipy shift/wrap, FFT, CUDA, `reikna`
- project reports n-dimensional Lenia
- no clear core test suite
- dormant project posture
- unpinned dependency posture

Citation:

- Chan, Bert Wang-Chak. *Lenia — Biology of Artificial Life*. arXiv:1812.05430.  
  https://arxiv.org/abs/1812.05430  
  **Not independently reviewed.**

---

## 2.8 FlowLenia

**Canonical repo:** https://github.com/erwanplantec/FlowLenia  
**Project:** **FlowLenia**  
**License verified:** **NO_LICENSE_FOUND / UNKNOWN** — not permissive  
**Snapshot:** 2026-12-03

License evidence (2026-12-03):

- GitHub API `license` field is `null`;
- `/license` endpoint returns 404;
- raw `LICENSE`, `LICENSE.md`, `LICENSE.txt`, and `COPYING` on `main` all return 404;
- `README.md` contains no license grant;
- `maxencefaldor/FlowLenia` returns 404.

The repository is public, but public visibility does not grant reuse rights. The arXiv paper is not a software license. **Do not copy FlowLenia source** without maintainer permission. Earlier `MIT` statements in this dossier are superseded; see `CORRECTION_LOG.md` C-002.

Source inspected:

- `flowlenia/`
- `FlowLenia.ipynb`
- `examples/`
- `scripts/`
- README metadata

Notable source facts:

- mass-conserving Lenia extension
- JAX-based implementation
- research experiments and model suite
- project is experimental

Citation:

- Plantec et al. *Flow Lenia: Towards open-ended evolution in cellular automata through mass conservation and parameter localization*. arXiv:2212.07906.  
  https://arxiv.org/abs/2212.07906  
  **Not independently reviewed.**

---

## 2.9 js-revca

**Canonical repo:** https://github.com/dmishin/js-revca  
**Project:** **js-revca**  
**License verified:** **MIT**  
**Snapshot:** 2026-12-01

Source inspected:

- JavaScript sources
- `src/`
- rule and pattern tooling
- tests
- `margolus-cpp` relationship

Notable source facts:

- reversible Margolus-style CA
- pattern conversion tools
- `is_invertible` checks
- `margolus-cpp` MIT reference

**Do not cite** `agar3s/js-revca`; that repo was **NOT_FOUND**.

---

## 2.10 TesseraGrid

**Canonical repo:** https://github.com/James-HoneyBadger/TesseraGrid  
**Project:** **TesseraGrid**  
**License verified:** **MIT**  
**Snapshot:** 2026-12-01

Source inspected:

- benchmark methodology
- `docs/performance.md`
- source layout
- CI configuration

Notable source facts:

- active Python CA
- benchmark methodology
- **Not verified** that benchmark figures were reproduced here

**Do not cite** `waleedasif322/TesseraGrid`; it was **NOT_FOUND**.

---

## 2.11 JuniMay casim

**Canonical repo:** https://github.com/JuniMay/casim  
**Project:** **casim**  
**License verified:** **MIT**  
**Snapshot:** 2026-12-01

Source inspected:

- Rust sources
- minimal engine structure
- double-buffer implementation
- PRNG absence

Uncertainty:

- canonical repo was verified via `gh api` in latest check
- lane identity details not fully merged; treat architecture facts as source-verified where cited.

---

## 2.12 CellularAutomata.jl

**Canonical repos observed:**

- https://github.com/natj/CellularAutomata.jl
- https://github.com/MartinuzziFrancesco/CellularAutomata.jl

**License verified:** **MIT**  
**Snapshot:** 2026-12-01

Notable facts:

- Julia CA
- multiple lineages/packages
- not fully merged into single canonical history here

---

# 3. Web / browser CA

## 3.1 Vivarium WebGPU

**Canonical repo:** https://github.com/WonderYard/vivarium  
**Project name:** **Vivarium**  
**Package name:** `@wonderyard/vivarium`  
**License verified:** **MIT**  
**Snapshot:** 2026-12-01

Source inspected:

- `src/`
- `src/systems/`
- WebGPU compute shaders
- examples
- TypeScript config
- README metadata

Notable source facts:

- WebGPU
- TypeGPU
- WGSL
- u32 grids
- double buffering / `newIds`
- wrapping uniform
- workgroup dispatch overhang handling
- seeded `mulberry32` shader RNG for `chance`
- device-loss recovery
- typed read/write APIs
- real-GPU browser test posture in project docs

No full UCA-compatible PRNG parity verified.

---

## 3.2 gpu-io

**Canonical repo:** https://github.com/amandaghassaei/gpu-io  
**License verified:** **MIT**  
**Snapshot:** 2026-12-01

Source inspected:

- `src/`
- `GPUComposer`, `GPULayer`, `GPUProgram`
- `numBuffers=2`
- typed layer docs
- shader compilation
- tests and browser matrix

Notable source facts:

- WebGL2 + WebGL1 GPGPU
- ping-pong outputs
- float16 polyfills
- GLSL3 → GLSL1 conversion
- WRAP/FILTER polyfills
- headless Chrome tests
- browser matrix docs
- no CA-specific benchmarks
- dormant posture

Citation:

- `gpu-io` bundled docs reference `amandaghassaei.com`.  
  https://amandaghassaei.com  
  **Not independently reviewed.**

---

## 3.3 GOLDE

**Canonical repo:** https://github.com/RyanJK5/GOLDE  
**Project name:** **GOLDE**  
**License verified:** **MIT**  
**Snapshot:** 2026-12-01

Source inspected:

- `LifeDataStructure`
- `LifeAlgorithm`
- `Topology`
- canonical quadtree/DAG caches
- `join`, `zero`, `successor`
- 8x8 base-case **65536-entry** table
- exact-N + greatest-power-of-2 decomposition
- torus ghost cells
- `std::stop_token` cancellation
- GTest
- RLE parsing
- `Format`, `Build & Test`, `Release` CI
- packed texture drawing

Notable limits:

- Life-only
- not general UCA contract
- not reproduced here

Citation:

- Gosper, R. *Exploiting Regularities in Large Cellular Spaces*, 1984.  
  **Not independently reviewed.**

---

## 3.4 Sandspiel

**Canonical repo:** https://github.com/MaxBittker/sandspiel  
**Project:** **Sandspiel**  
**License verified:** **MIT**  
**Snapshot:** 2026-12-01

Source inspected:

- Rust + wasm-bindgen + wasm-pack
- `cells()` raw pointer API
- `tick()` implementation
- WebGL rendering
- project structure

Notable facts:

- falling-sand simulation, not full CA
- useful WASM + rendering pattern reference
- no candidate code copied

---

## 3.5 Other web candidates

Verified source/primary metadata at snapshot; not all reproduced.

| Candidate | Canonical URL | License posture | Notes |
|---|---|---|---|
| **cazala/automata** | https://github.com/cazala/automata | **No license found** | WebGPU-only; no sim worker found; Cloudflare backend separate |
| **HexLife** | `chirs/hexlife` **NOT_FOUND**; `a-statefull/HexLife` **NOT_FOUND** | **No canonical repo found** | earlier worker transfer/recycling notes cannot be attributed to a current canonical source; not copyable |
| **cellarium** | https://github.com/AlexDaProgrammer/cellarium | **No license found** | Canvas2D/OffscreenCanvas; source-posted benchmark not reproduced |
| **piellardj/game-of-life-webgl** | https://github.com/piellardj/game-of-life-webgl | **No license found** | texel packing; reimplement technique only |
| **Ne0nWinds WebGPU CA** | https://github.com/Ne0nWinds/WebGPU-Cellular-Automata | **No license found** | WebGPU reference only |
| **GPU.js** | https://github.com/gpujs/gpu.js | **MIT** | JS→GPU transpiler; CPU fallback; no deterministic CA contract |
| **thi-ng webgl-game-of-life** | https://github.com/thi-ng/umbrella | **Apache-2.0** | ping-pong WebGL reference |
| **SIMDgameoflife** | https://github.com/lemire/SIMDgameoflife | **No license found** | bit-per-cell AVX2; project claims not reproduced |
| **physics_automata** | https://github.com/mikolajlubiak/physics_automata | **AGPL-3.0** | avoid license conflict |

---

# 4. GPU / WASM / SIMD / cache references

## 4.1 CUDA / OpenCL

- **GPU-Cellular-Automata**  
  https://github.com/dcagigas/GPU-Cellular-Automata  
  License **GPL-3.0** (`LICENSE`)  
  CUDA source for Game of Life, Forest Fire, Cyclic CA, and WireWorld; Look-Up Table, AN5D temporal blocking, packet coding.  
  Paper: Cagigas-Muñiz et al., *Efficient simulation execution of cellular automata on GPU*, Simulation Modelling Practice and Theory 118 (2022), DOI `10.1016/j.simpat.2022.102519`.  
  Project-reported speedups not reproduced. The former URL `bryanoliveira/GPU-Cellular-Automata` is 404; `kyriakosskordilis/GPU-Cellular-Automata` is also 404. `bryanoliveira/cellular-automata` is a separate MIT repository. The earlier tree claims `ca_cuda/`, `measurements/`, `tests/`, and `examples/` are not present in `dcagigas` (2026-12-03).

- **bryanoliveira/cellular-automata**  
  https://github.com/bryanoliveira/cellular-automata  
  License **MIT**  
  C++17 CUDA/OpenMP/OpenGL dense Life  
  no runtime rules, no test/CI found  
  author methodology + measurements not reproduced.

- **GPU-Life**  
  https://github.com/JedStephens/GPU-Life  
  canonical repo verified  
  license **Not verified**  
  CUDA + C++ CMake Life-only.

- **gpca**  
  https://github.com/izouxv/gpca  
  no license found  
  CUDA + OpenCV CA filtering  
  not CA-general.

- **CAGPU**  
  https://github.com/NikitaIT/CAGPU  
  MIT  
  CUDA + C++ Life-only  
  dormant.

- **CellularAutomataGPU**  
  https://github.com/witlock/gpu-cellular-automata  
  no license found  
  CUDA + OpenGL Life reference.

- **OpenCL GPU-Life**  
  https://github.com/bfly123/OpenCL_GPU_Life  
  no license found  
  OpenCL Life reference.

## 4.2 WASM / bit-packing

- **sandspiel** — MIT Rust/WASM; see §3.4.
- **js-revca `margolus-cpp`** — MIT; reversible reference; not copied.
- **bit-packed CA** — general technique; no external no-license source copied.
- **Ne0nWinds** — no license found; not used.

## 4.3 HashLife / sparse

- **Golly** — GPL-2.0-or-later; see §2.4.
- **GOLDE** — MIT; see §3.3.
- **johnhw/hashlife** — MIT C/Python reference; tests/timeit.
- **favalosdev/golback** — MIT Rust HashLife; crates.io `0.3.3`.
- **GOLLY Ready** — separate GPL-3.0 project; not a HashLife reference only.

## 4.4 Cache / vectorization

- UCA `docs/PERFORMANCE.md`
- DynamicGrids.jl source and processors
- TesseraGrid benchmark methodology
- SciPy `convolve2d` technique reference
- CPU SIMD patterns from project reports; no independently reproduced SIMD numbers

---

# 5. Python scientific CA candidates

Not fully exhaustive; major verified lane candidates included.

| Candidate | Canonical URL | License | Notes |
|---|---|---|---|
| **CellPyLib** | https://github.com/lantunes/cellpylib | Apache-2.0 | see §2.1 |
| **CAX** | https://github.com/maxencefaldor/cax | MIT | see §2.2 |
| **Lenia** | https://github.com/Chakazul/Lenia | MIT | see §2.7 |
| **FlowLenia** | https://github.com/erwanplantec/FlowLenia | **NO_LICENSE_FOUND** | see §2.8; do not copy |
| **CellularAutomata.jl** | https://github.com/natj/CellularAutomata.jl | MIT | Julia |
| **GPU-Cellular-Automata** | https://github.com/dcagigas/GPU-Cellular-Automata | GPL-3.0 | CUDA reference; copyleft review |
| **js-revca** | https://github.com/dmishin/js-revca | MIT | see §2.9 |
| **TesseraGrid** | https://github.com/James-HoneyBadger/TesseraGrid | MIT | see §2.10 |
| **casim** | https://github.com/JuniMay/casim | MIT | see §2.11 |
| **CuPy** | https://github.com/cupy/cupy | MIT | not installed/tested |
| **Numba** | https://github.com/numba/numba | BSD-2-Clause | not installed/tested |
| **NCAtorch** | https://github.com/diegobernardes/ncatorch | MIT | NCA adjacent; not UCA parity |
| **Growing NCA** | https://github.com/distillpub/selforg-2021 | CC-BY-4.0 content | NCA adjacent |
| **DiffLogic CA** | https://github.com/FleischmanPeter/DiffLogicCA | **Not verified** | not copied |

---

# 6. Novel CA / epidemiology references

## 6.1 Reversible CA

- js-revca — MIT; see §2.9.
- reversible Margolus references.
- `golback` — MIT Rust HashLife.
- reversibility claims require inverse tests.

## 6.2 Neural CA

- **Growing Neural Cellular Automata**  
  https://distill.pub/2020/growing-ca/  
  content license observed CC-BY-4.0  
  reference repo https://github.com/distillpub/selforg-2021  
  CC-BY-4.0  
  not UCA contract parity.

- **NCAtorch**  
  https://github.com/diegobernardes/ncatorch  
  MIT  
  typed YAML + pydantic + registries  
  not reproduced.

- **DiffLogic CA**  
  https://github.com/FleischmanPeter/DiffLogicCA  
  license **Not verified**  
  no code copied.

- **Differentiable CA**  
  preprint references  
  repository **Not verified**.

## 6.3 Scientific CA

- Lenia arXiv:1812.05430.
- FlowLenia arXiv:2212.07906.
- Ready Nature citation (see §2.5) not independently reviewed.
- HashLife Gosper 1984 not independently reviewed.

## 6.4 Epidemiology adjacent

- **epiabm**  
  https://github.com/SABS-R3-Epidemiology/epiabm  
  **BSD-3-Clause**  
  epidemiological agent model; not dense CA parity.

---

# 7. Standards

## JSON Schema

- JSON Schema home: https://json-schema.org/
- JSON Schema draft **2020-12**: https://json-schema.org/draft/2020-12
- UCA local schema: `shared/schemas/model.schema.json`

## Package licensing

- SPDX license list: https://spdx.org/licenses/
- `package.json` metadata docs: https://docs.npmjs.com/cli/v11/configuring-npm/package-json
- PEP 621 packaging: https://peps.python.org/pep-0621/

## Security standards

- **OWASP Top 10 for LLM Applications**: https://owasp.org/www-project-top-10-for-large-language-model-applications/  
  general LLM app risk guidance; not a CA security audit.
- **OWASP ASVS**: https://owasp.org/www-project-application-security-verification-standard/  
  not performed here.
- **OpenSSF Scorecard**: https://scorecard.dev/  
  not run here.
- **CycloneDX SBOM**: https://cyclonedx.org/  
  not generated here.
- **SPDX SBOM**: https://spdx.dev/  
  not generated here.

---

# 8. Search and verification sources

Research lanes used primary repositories and source paths listed above. Additional verification commands used read-only GitHub API inspection, e.g.:

```bash
gh api repos/<owner>/<repo> --jq '.license.spdx_id'
gh api repos/<owner>/<repo>/license --jq '.license.spdx_id'
```

No candidate packages installed. No untrusted scripts executed. No source copied. No clones required for core findings.

---

# 9. Source index by deliverable

| Deliverable | Main evidence |
|---|---|
| `OPEN_SOURCE_LANDSCAPE.md` | UCA source, primary candidate repos, research-lane findings |
| `UCA_ENGINE_BASELINE.md` | UCA docs, source, schema, `scripts/verify.sh`, `scripts/bench.py` |
| `PROJECT_COMPARISON.md` | Candidate primary sources, license evidence, scoring |
| `ARCHITECTURE_DEEP_DIVE.md` | UCA source + candidate source paths |
| `PERFORMANCE_TECHNIQUES.md` | UCA `docs/PERFORMANCE.md`, `scripts/bench.py`, external project evidence |
| `FEATURE_GAP_ANALYSIS.md` | UCA source + candidate feature source |
| `LICENSE_AND_SECURITY_REVIEW.md` | LICENSE files, package metadata, GitHub license API, SPDX, local checks |
| `ADOPTION_ROADMAP.md` | Cross-reference to above + UCA architecture |
| `PROJECT_CATALOGUE.json` | Machine-readable source/license snapshot |
| `RESEARCH_SUMMARY.md` | Executive synthesis |

---

# 10. Known bibliography limitations

- Not a full literature review of CA mathematics.
- Not a full OSS release-monitoring system.
- Some candidate versions are snapshot-only.
- Some candidate source inspection was shallower than for top projects.
- External license evidence can change; recheck before legal/adoption decisions.
- No legal opinion.
- No formal security audit.
- No independent benchmark reproduction for external projects.
- No verification of patent claims.
- No verification of every repository's CI in depth.
- No guarantee that all possible CA projects were discovered.
