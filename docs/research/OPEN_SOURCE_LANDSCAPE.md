# Open-Source Cellular Automata Ecosystem Landscape

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Research date:** 2026-12-01  
**Target repository:** `/home/hype/projects/universal-cellular-automata` (**UCA Engine**)  
**Scope:** Evidence-based due diligence for architecture, simulation semantics, performance, web/Python integration, scientific reproducibility, licensing, security, feature gaps, and adoption.  
**Application source code modified:** No. Only research artifacts under `docs/research/` are added. No candidate package was installed; no untrusted repository script was executed; no candidate source was copied.

This report is technical due diligence, not formal legal advice.

---

## 1. Executive overview

UCA Engine is not a thin Conway’s Game of Life widget. Its strongest and most distinctive engineering property is **contract-first, model-as-data cellular automata** with a **single normative semantic contract** implemented independently in Python/NumPy and TypeScript/typed arrays, plus a naive independent reference implementation. `docs/SEMANTICS.md` defines exact offsets, boundary mappings, update ordering, state representation, and deterministic PRNG consumption; shared JSON schemas, models, patterns, and generated fixtures keep implementations synchronized. `scripts/verify.sh` is the full correctness gate. On this checkout it passed on WSL2 Ubuntu x86_64 with Python 3.14.4 and Node v24.21.0: **201 Python tests**, model validation, **9 pattern checks**, byte-identical fixture regeneration, TypeScript typecheck, **93 web tests**, and Vite build; final line `all gates green`.

Most public open-source CA projects are **not direct substitutes**. They usually optimize one niche:

- general Life-style engines;
- multidimensional/multistate rule libraries;
- reversible CA;
- stochastic CA;
- continuous Lenia-style systems;
- high-performance Life engines using HashLife or GPU acceleration;
- artificial-life or scientific frameworks;
- web demos;
- Python numerical kernels; or
- adjacent ecosystems such as neural cellular automata, cellular Potts, agent-based modeling, and epidemiology.

The closest *functional* analogues are **CellPyLib**, **DynamicGrids.jl**, **CAX**, **Lenia**, and **Golly**. The strongest *architecture* references are **DynamicGrids.jl**, **Golly’s `lifealgo` boundary**, **CellPyLib’s `BaseRule`**, **CAX’s typed `ComplexSystem` + `Rule`**, and **GPU/WebGPU ping-pong compute references**. UCA is stronger than these individual projects on **normative cross-language semantics, independent reference implementation, byte-identical generated fixtures, strict validation, and reproducible verification**. UCA should not rewrite around a single competitor.

See `PROJECT_COMPARISON.md` for scoring and recommendations, `ARCHITECTURE_DEEP_DIVE.md` for source-level analysis, `PERFORMANCE_TECHNIQUES.md` for optimization evidence, `FEATURE_GAP_ANALYSIS.md` for gaps, `LICENSE_AND_SECURITY_REVIEW.md` for licensing/security, `ADOPTION_ROADMAP.md` for actions, `RESEARCH_SUMMARY.md` for concise conclusions, and `REFERENCES.md` for the complete source register.

---

## 2. UCA Engine verified baseline summary

Verified against actual source code, not only README claims. Full detail is in `UCA_ENGINE_BASELINE.md`.

### Languages and packages

- **Python:** `python/uca-engine`, package `uca_engine`, version `1.0.0`, Python `>=3.10`, NumPy `>=1.26`; optional `viz` extra uses matplotlib. CLI entry point `uca`; current repo venv is uv-created and has no `pip`; verification uses `python -m uca_engine.cli`.  
- **Web:** `web/universal-cellular-automata-web`, private Vite 5 + React 18 + TypeScript `strict`, Vitest; mirrors Python `Simulation`, `validateModel`, `Mulberry32`, `stepSync`, `cellValue`.  
- **Shared:** JSON Schema Draft 2020-12 `shared/schemas/model.schema.json`; `shared/schemas/initialization.json`; 20 shared models; 9 shared patterns; generated fixtures under `shared/fixtures/`.  
- **Scripts:** `scripts/reference_impl.py` naive pure-Python independent reference; `scripts/gen_fixtures.py`; `scripts/gen_rng_fixtures.py`; `scripts/bench.py`; `scripts/verify.sh`.  
- **Environment inspected:** WSL2 Ubuntu, Linux x86_64; host has 8 GB RAM; Node 24.21.0; Python 3.14.4. ARM64 was not tested.

### Simulation semantics

- **Dimensions:** 1D, 2D, 3D dense grids; no sparse unbounded grids.  
- **States:** discrete `int32`, or continuous `float32`; 2..65536 states; max cells `1<<24`; max neighborhood offsets 4096.  
- **Neighborhoods:** `moore`, `von_neumann`, `custom`; offsets sorted unique lexicographic, zero removed; per-axis mapping.  
- **Boundaries:** `periodic`, `dead`, `reflective`, `clamp`; exact index mappings in `docs/SEMANTICS.md`.  
- **Update order:** `synchronous`, `sequential`, `random`; sequential and random have immediate visibility; random order uses same Mulberry32 stream; not necessarily equivalent to synchronous.  
- **RNG:** `Mulberry32`, exact 32-bit wrapping, seed 0 default; cross-language identical; draw order is normative; no OS randomness; `step_back` does not rewind RNG.  
- **Rules:** 13 types: `life`, `generations`, `elementary`, `totalistic`, `cyclic`, `majority`, `immigration`, `stochastic_fire`, `excitable`, `epidemic`, `vegetation`, `continuous`, `expression`.  
- **Expression:** restricted tokenizer + recursive-descent evaluator; no `eval`; bindings `s,n,t,x,y,z,g`, function `r()`, constants `pi,e`; functions `if,min,max,floor,abs`; operators `and,or,not`; division-by-zero → 0; output rounded `floor(v+0.5)`, clipped to states; `n` = count of neighbours equal to 1; `t` = neighbour sum; `g` = generation. Python/TS parity is shared-fixture tested but some subtle differences should remain documented.  
- **Continuous:** Lenia-style synchronous rule; radius 13, Moore `R`, sigma `.017`, mu `.15`, dt `.1`, smooth Gaussian kernel and `G`, `float32`, clip `[0,1]`, pinned boundary handling; Python and TS currently agree to `1e-6`, not bit-exact.  
- **Stochastic:** fixed PRNG draw order and draw counts for `stochastic_fire`, `vegetation`, `epidemic`, `immigration`/random paths; expression `r` draws are order-sensitive; `sequential`/`random` are compared only within same mode.  
- **History:** snapshot history; default 64; push full copy before step; `step_back` pops; no delta encoding, no RNG rewind, no branching, no deterministic replay export.  
- **Serialization:** strict model JSON; `to_dict`/`from_dict`; round 6 floats; unknown rule rejected; structured `{code,message,path}`; no arbitrary code in models.  
- **Initialization:** `empty`, `uniform`, `random`, `random_states`, `noise`, `centered`, `pattern`, `from_array`, `density`, etc. per shared schema; exact PRNG draw behavior in contract; `reset` reinitializes and does not reset the PRNG; `clear` does not reset the PRNG; `randomize` consumes PRNG draws and does **not** reset the PRNG. (Corrected 2026-12-03; earlier “randomize resets” was wrong.)  
- **Performance:** dense arrays; NumPy padded strided accumulation; TypeScript typed arrays; no GPU; single-threaded; Web Worker designed not implemented; 3D studio renders 2D slices. UCA `docs/PERFORMANCE.md` gives measured `scripts/bench.py` numbers on Linux x86_64 Python 3.14.4 NumPy 2.5.5; they are **project-local measurements**, not reproduced here. Synchronous vectorized examples around **39–66M cell updates/s** in docs; sequential is ~300× slower for Life example; stochastic full-grid draws allocate full arrays. See `PERFORMANCE_TECHNIQUES.md`.  
- **Rendering:** decoupled Canvas 2D; `requestAnimationFrame`; `ImageData`/`Uint32Array`; single `putImageData`; zoom/pan; cell editing; `web/src/workers/` exists but is empty; 3D rendering is 2D slice at `z=0`; no WebGL/WebGPU.  
- **UX:** browser studio model picker, transport, rule editor, live stats, pattern library, sweeps, import/export, keyboard, mobile-first; CLI `uca list/run/validate/experiment/patterns/init`.  
- **Testing:** Python `pytest`, web Vitest, generated fixture reproducibility, naive reference, library sync, no app CI in repo, no GPU/browser e2e in verify.sh; `web/verify.cjs` ad-hoc not part of full gate.  
- **Docs:** normative `docs/SEMANTICS.md`, architecture, performance, roadmap, spec; honest limitations; no LICENSE file found in this checkout.

---

## 3. Research methodology

### 3.1 First inspected real repository

Before external research, inspected actual files and source:

- `README.md`, `CHANGELOG.md`, `docs/`, `AGENTS.md`, project spec, semantics, architecture, performance, roadmap.  
- `python/pyproject.toml`, `python/uca_engine/`, `python/tests/`.  
- `web/package.json`, `web/src/`, `web/tests/`, `web/src/simulation`, `web/src/rendering`, `web/src/components`, `web/src/workers`.  
- `shared/schemas`, `shared/models`, `shared/patterns`, `shared/fixtures`.  
- `scripts/reference_impl.py`, `scripts/gen_fixtures.py`, `scripts/gen_rng_fixtures.py`, `scripts/bench.py`, `scripts/verify.sh`.  
- Git state and repository history: `git status`, `git log`; repository has no commits yet on `master`, all files currently untracked.  
- Full verification: ran `scripts/verify.sh`; passed all gates.  
- Confirmed x86_64 with `uname -m`, WSL2 Ubuntu.

No app source was modified. Research outputs are new docs only.

### 3.2 Research tools actually available

Verified available tools in this environment; not invented:

- Native `websearch`, `webfetch`.  
- Code Mode `execute` + `search`.  
- MCP namespaces: `tinyfish`, `exa`, `firecrawl`, `github`, `gh_grep`, `context7`, `deepwiki`.  
- `tools.tinyfish.search`, `tools.tinyfish.fetch_content`, `tools.tinyfish.run_deep_research_async`, `tools.exa.web_search_exa`, `tools.exa.web_fetch_exa`, `tools.firecrawl.firecrawl_search`, `tools.firecrawl.firecrawl_research_search_papers`, `tools.github.search_repositories`, `tools.github.search_code`, `tools.github.search_commits`, `tools.github.ui_get`.  
- Shell `gh` CLI 2.102.0, authenticated to GitHub with `repo`, `read:org`, `workflow`, `gist`, `https`; used read-only `gh api`, `gh repo view`, `gh search repos`.  
- Local shell for `git`, `grep`, `find`, `npm`, `python`, `uname`, etc.

**Not verified / not assumed:** `pip`, `uv` inside repo venv for this task; `codex`, `antigravity`, `claude`, `pstack`, `poteto-mode`; any unlisted MCP. Preferred source `context7` for library docs exists but candidate source was inspected directly.

### 3.3 Discovery channels

Used multiple independent channels and search patterns; not limited to famous repositories or star counts:

1. GitHub repository/topic search and GitHub code search where available.  
2. GitHub CLI `gh search repos`, `gh repo view`, `gh api repos/<repo>/license`.  
3. Official project websites and docs.  
4. Official package registries when visible; not installed.  
5. Source-forge/GitHub mirrors where canonical project hosts differ.  
6. README, docs, LICENSE, tests, CI, release histories, issues/PRs when accessible.  
7. Technical papers and publication references for scientific frameworks and novel CA.  
8. TinyFish/Exa/Firecrawl/native web search/fetch for web and academic sources.

Search patterns included: `cellular automata engine open source`, `cellular automata simulation framework GitHub`, `cellular automata JavaScript TypeScript`, `cellular automata web worker simulation`, `cellular automata Python NumPy engine`, `GPU cellular automata simulator`, `WebGPU cellular automata`, `cellular automata sparse grid implementation`, `multidimensional cellular automata library`, `reversible cellular automata implementation`, `probabilistic cellular automata Python`, `cellular automata scientific visualization`, `cellular automata rule engine`, `cellular automata benchmark performance`, `cellular automata simulation WebAssembly`, `cellular automata parallel computing`, plus expansions for `HashLife`, `Lenia`, `Margolus`, `SIMDgameoflife`, `gpu-io`, `vivarium`, `CAX`, `CellPyLib`, `DynamicGrids`, `NetLogo`, `Ready`, `CompuCell3D`, `Morpheus`, `NCA`, `MarkovJunior`, `FlowLenia`, `chouca`, `pycelle`, `CuPy`, `Numba`, `JAX`, `sandspiel`, `gpu.js`, `WebGPU`, `WASM`, `OffscreenCanvas`, `SharedArrayBuffer`, `COOP/COEP`, `transferables`, `ring buffer`, `texel packing`, `bit-packed`, `sparse`, `chunked`, `tiled`, `hashlife`, `reversible`, `quadtree`, `Lenia`, `PyTorch`, `TensorFlow`, `NCA`, `differentiable CA`, `automated rule discovery`, `NetLogo BehaviorSpace`, `GP rule discovery`, `self-replication`, `epidemic`, `ecology`, `pattern formation`, `computational physics`, `artificial life`, `CAX benchmark`, `TesseraGrid benchmark`, `GOLDE`, `GPU-Cellular-Automata`, `bryanoliveira`, `SIMD`, `AVX2`, `SSE`, `AVX-512`, `WebGPU`, `WebGL2`, `WASM`, `Rust`, `C`, `C++`, `CUDA`, `OpenCL`, `OpenMP`, `MPI`, `FastFlow`, `CGOL`, `Game of Life`, `RuleLoader`, `B/S`, `k-color`, `totalistic`, `outer-totalistic`, `asynchronous`, `sequential`, `random`, `stochastic`, `probabilistic`, `continuous`, `multistate`, `3D`, `2D`, `1D`, `unbounded`, `infinite`, `periodic`, `wrap`, `torus`, `clamp`, `reflective`, `dead`, `boundary`, `neighborhood`, `Moore`, `von Neumann`, `radius`, `kernel`, `pattern database`, `RLE`, `Life 1.06`, `CellML`, `SBML`, `UCA`, `model schema`, `semantic contract`, `fixtures`, `parity`, `cross-language`, `PRNG`, `Mulberry32`, `PCG`, `xoshiro`, `SplitMix`, `deterministic`, `replay`, `undo`, `time-travel`, `snapshot`, `delta`, `checkpoint`, `history`, `branching`, `serialization`, `interchange`, `plugin`, `extension`, `rule registry`, `numerical precision`, `int32`, `float32`, `float64`, `bit-packing`, `memory`, `cache`, `SIMD`, `Web Worker`, `Module Worker`, `SharedArrayBuffer`, `Atomics`, `cancellation`, `backpressure`, `OffscreenCanvas`, `rendering`, `Canvas2D`, `WebGL`, `WebGPU`, `GPU compute`, `texture`, `ping-pong`, `double buffer`, `incremental rendering`, `dirty rectangle`, `viewport culling`, `HiDPI`, `heatmap`, `analytics`, `benchmark`, `reproducible`, `scientific validation`, `experiment`, `parameter sweep`, `seed`, `fitness`, `rule discovery`, `GA`, `genetic programming`, `Markov`, `neural`, `NCA`, `Lenia`, `FlowLenia`, `Powder Toy`, `Sandspiel`, `falling sand`, `HashLife`, `sparse`, `unbounded`, `scientific computing`, `Julia`, `Python`, `TypeScript`, `React`, `Rust`, `C++`, `WebAssembly`, `distributed simulation`, `parallel CA`, `GPU`, `CUDA`, `OpenCL`, `WebGPU`, `MPI`, `HPC`, `artificial life`, `ecology`, `epidemiology`, `pattern formation`, `complex systems`, `mathematical modeling`, `computational biology`, `physics`, `self-organization`, `emergent behavior`, `reproducibility`, `reproducible research`, `scientific visualization`, `scientific computing`, `analytics`, `benchmark methodology`, `performance regression`, `golden fixtures`, `determinism`, `endianness`, `numerical correctness`, `precision`, `rounding`, `clipping`, `random draw order`, `PRNG`, `seed`, `reproducibility`, `serialization`, `state`, `snapshot`, `history`, `undo`, `replay`, `branch`, `schema`, `plugin`, `rule`, `grid`, `neighborhood`, `boundary`, `update`, `scheduler`, `asynchronous`, `synchronous`, `parallel`, `distributed`, `GPU`, `CPU`, `SIMD`, `WASM`, `Worker`, `WebGL`, `WebGPU`, `Canvas`, `React`, `Python`, `NumPy`, `SciPy`, `Numba`, `JAX`, `CuPy`, `PyTorch`, `Cython`, `CUDA`, `OpenCL`, `Rust`, `C`, `C++`, `Julia`, `Go`, `JavaScript`, `TypeScript`, `official docs`, `source inspection`, `release`, `license`, `maintenance`, `testing`, `CI`, `security`, `limitations`, `negative findings`, `not worth adopting`.

Expanded terms based on discovered technologies: HashLife/quadtree, Lenia/continuous kernels, neural/differentiable CA, cellular Potts, agent-based modeling, epidemiology, reversible Margolus, bit-packing, texel packing, ping-pong, module workers, transferables, COOP/COEP, WASM-pack, CUDA, OpenCL, WebGPU, FastFlow, JAX, Numba, CuPy, SciPy, pattern formats, BehaviorSpace, GP rule discovery.

### 3.4 Source-level inspection method

For strongest candidates, inspected public source structure, core abstractions, build/test config, license, docs, and known limitations. Did **not** copy substantial source. Did **not** run builds or tests from untrusted projects. Did **not** clone every repo. Where shallow clone/selective retrieval would be used, it would go under `/tmp/opencode`, not app source. No candidate packages installed globally or locally.

**Source-level inspected set includes:** UCA itself; `CellPyLib`; `DynamicGrids.jl`; Golly `lifealgo` docs/source references; `Seagull` where available; `casim`; `js-revca` (`dmishin/js-revca`); gerzin C++ CA project where available; `TesseraGrid`; `HexLife`; `cazala/automata`; `cellarium`; `LifeViewer`; `LifeLab`; `chopikus/...HashLife`; `dhool`; `Powder-Sim`; `utomata`; `CAX`; `Lenia`; `CellPyLib-3d`; `Ready`; `FLAMEGPU`; `vivarium`; `gpu-io`; `GOLDE`; `GOLDE`; `sandspiel`; `gpu.js`; `SIMDgameoflife`; `webgl-game-of-life`; `johnhw/hashlife`; `golback`; `NetLogo`; `MarkovJunior`; `FlowLenia`; `Growing NCA`; `DiffLogic`; `NCAtorch`; `SciPy`, `CuPy`, `Numba`, `JAX`, `PyTorch`, `pycelle`, `GPU-Cellular-Automata`, `CAGPU`, `BorisTheBrave/gol`, `self-organising-systems`, `chouca`, `epiabm`, `Morpheus`, `CompuCell3D`, `CellularAutomata.jl`. Some entries are marked **Not verified** where canonical URL/license/source inspection was insufficient.

### 3.5 Resource constraints

WSL2 Ubuntu 8 GB RAM. Avoided reinstalling dependencies, avoided cloning many repos, preferred parallel web research, limited concurrency, no builds from untrusted projects, no install scripts, no global package installs, no executing candidate code. Temp research would use `/tmp/opencode`. Only temporary research downloads created by this task would be removed; no user project data deleted.

---

## 4. Main project categories

### Category A — Direct CA engines

Complete reusable/extensible simulation engines. Examples verified or discovered: **CellPyLib**, **DynamicGrids.jl**, **Golly**, **GollyGang/ready**, **casim**, **js-revca**, **Lenia**, **CAX**, **CellPyLib-3d**, **CellularAutomata.jl**, **Netomaton**, **MarkovJunior**, **Powder Toy**, **Sandspiel**, **GPU-Life**, **TesseraGrid**, **GOLDE**, **gerzin**, **Seagull**, **CellularAutomataEngine**, **cellauto**, **terra**, **CompuCell3D**, **Morpheus**, **NetLogo**, **FLAMEGPU**. See catalogue.

### Category B — Web-based CA simulators

Browser JS/TS/React/Canvas/WebGL/WebGPU/Workers/WASM. Examples: **cazala/automata**, **HexLife**, **cellarium**, **LifeViewer**, **LifeLab**, **chirs/...life**, **HashLife web**, **Powder-Sim**, **sandspiel**, **webgpu-cca**, **vivarium**, **WebGPU-Cellular-Automata**, **gpu.js**, **webgl-game-of-life**, **webgl-game-of-life Apache**, **SandSpiel**, **sandspiel**, **automata-arcade**, **cellular-automata-gpu**, **zhen-wei**, **pozyx/CAE**, **color-automata**, **langtons-ant**, **sandpile**, **cellular-automaton**. No common SAB/COOP/COEP precedent found; most use one module worker + transferables or no worker. See `ARCHITECTURE_DEEP_DIVE.md` and `PERFORMANCE_TECHNIQUES.md`.

### Category C — Python and scientific computing

NumPy CA engines, SciPy convolution, Numba, JAX, PyTorch, CuPy, Cython, scientific simulation. Examples: **CellPyLib**, **CAX**, **Lenia**, **CellPyLib-3d**, **pyca**, **PyEvolve/fast-automata**, **GPU-Cellular-Automata**, **CAGPU**, **BorisTheBrave/gol**, **pycelle**, **CuPy**, **Numba**, **SciPy**, **JAX**, **PyTorch**, **NCA**, **jax-nca**, **NCAtorch**, **chouca**, **Lenia**, **FlowLenia**, **CellPyLib**. Python package vs engine distinction matters: NumPy/SciPy/Numba/JAX/CuPy are numerical substrates, not normative CA semantics by themselves. Neural CA is adjacent, not conventional discrete CA.

### Category D — High-performance and GPU engines

CUDA, OpenCL, WebGPU, WebGL compute, SIMD, CPU cache, bit-packed, sparse, tiled, chunked. Examples: **Golly**, **Ready**, **FLAMEGPU**, **GOLDE**, **GPU-Life**, **vivarium**, **gpu-io**, **webgpu-cca**, **gpu.js**, **webgl-game-of-life**, **SIMDgameoflife**, **Sandspiel**, **physics_automata**, **sysl-lang/automata**, **bryanoliveira/cellular-automata**, **GPU-Cellular-Automata**, **CAGPU**, **BorisTheBrave/gol**, **gerzin**, **FastFlow/OpenMP**, **Lenia FFT/reikna CUDA**, **JAX/CuPy/PyTorch**, **HashLife**, **MarkovJunior**, **sparse/chunked techniques**. Performance techniques are not automatically appropriate; UCA’s normative semantics and stochastic draw order constrain GPU/sparse choices.

### Category E — Research and scientific frameworks

Artificial life, complex systems, mathematical modeling, computational physics/biology, ecology/epidemiology, pattern formation, self-organization. Examples: **NetLogo**, **Ready**, **CompuCell3D**, **Morpheus**, **CellPyLib**, **DynamicGrids.jl**, **Lenia**, **FlowLenia**, **MarkovJunior**, **Golly**, **Chouca**, **epiabm**, **FLAMEGPU**, **NCA**, **automated rule discovery** references. Reproducibility, experiment configuration, analytics, validation are key. **Neural cellular automata** is separate from conventional discrete CA unless architecture is directly relevant.

### Category F — Ecosystem and supporting libraries

Grid libraries, neighborhood generators, rule interpreters, pattern DBs, visualization, serialization, history, deterministic RNG, benchmarking, analytics, graph/heatmap. Examples: **CellPyLib**, **DynamicGrids.jl**, **SciPy**, **CuPy**, **Numba**, **JAX**, **CAX**, **PyTorch**, **Mulberry32/PCG/xoshiro references**, **Golly pattern I/O**, **LifeViewer**, **RLE**, **MarkovJunior**, **NetLogo BehaviorSpace**, **TesseraGrid benchmark**, **GPU test frameworks**, **gpu.js**, **gpu-io**, **OffscreenCanvas**, **React/Canvas/WebGL/WebGPU libs**. Supporting libs need not be full CA engines.

---

## 5. Discovery results

Minimum target: **at least 30 candidate projects** unless documented search limitation. **At least 12 high-relevance shortlisted** where evidence exists. **At least 6 source-level inspected** where accessible. **Mature and experimental** included. **Direct competitors and supporting libraries** included. **No duplicates/superficial forks.** **Negative findings** included. See `PROJECT_CATALOGUE.json` machine-readable catalogue and `PROJECT_COMPARISON.md`.

Candidate count is not quality. Stars are not primary. Recent timestamp alone is not active maintenance. Mutable info checked 2026-12-01. Unknown/Not verified used where evidence unavailable.

---

## 6. Key findings

1. **UCA’s cross-language deterministic contract is rare.** Most projects choose one language, one numerical backend, or “same algorithm” informally. UCA has normative `SEMANTICS.md`, independent reference, generated byte-identical fixtures, exact int32, float32 tolerance, PRNG draw order, strict schemas, and verify gate.  
2. **General extensibility and performance usually trade off.** CellPyLib and DynamicGrids have elegant rule abstractions but do not match UCA’s dual-engine contract; GPU projects accelerate subsets but reduce runtime rule support.  
3. **No serious candidate is a drop-in replacement.** Adopt concepts/components selectively; do not replace UCA core.  
4. **Performance needs a synchronous fast path.** UCA synchronous updates are vectorizable; sequential/random updates are inherently ordered. Bit-packing, SIMD, sparse HashLife, GPU ping-pong, and WASM are only safe under explicit semantic restrictions.  
5. **Web Worker design is mature in ecosystem but not shipped in UCA.** Recommended future: module worker, pure `step`, batched ticks, transferables, recycling, cooperative cancellation, worker-owned grid/history, no SAB initially.  
6. **WebGPU/WebGL are promising but not reproducibility-free.** WebGPU uses f32 and implementation-specific details; random/draw order differs; sequential/random are not safe. Synchronous deterministic Life-like rules can be a separate fast path if byte parity not claimed.  
7. **HashLife is powerful but semantic mismatch.** Golly/GOLDE HashLife targets sparse unbounded Life-like synchronous rules, not UCA’s dense bounded stochastic multistate contract.  
8. **Python ecosystem offers strong numerical substrates.** NumPy already used; SciPy convolution/FFT can be optional references; Numba/JAX/CuPy accelerate but change RNG, precision, determinism; don’t adopt without contract-preserving wrappers.  
9. **Scientific reproducibility features are valuable.** NetLogo BehaviorSpace, parameter sweeps, seeds, repetitions, output tables, experiment XML, CAX/JAX, TesseraGrid benchmarks, golden fixtures. UCA has sweeps but can improve reproducible experiment metadata, replay, branching.  
10. **Neural CA is adjacent.** Growing NCA, DiffLogic, NCAtorch, Martin/CAX NCA support are not conventional CA engines; keep separate.  
11. **Licensing is a hard gate.** Many useful projects are GPL/AGPL; some lack license; UCA itself has no LICENSE file. Do not copy code before verifying license and distribution model.  
12. **No formal security/legal audit.** No candidate executed; no package install; no malware scan; license + security here are technical due diligence only.

---

## 7. Important limitations

- Search cannot prove exhaustiveness; no guarantee every CA project on GitHub/web found.  
- Not every discovered candidate fully source-inspected; unknowns marked.  
- No independent re-run of candidate test suites; no candidate benchmarks independently measured; external performance claims are **author claims** unless explicitly noted.  
- UCA baseline verified via source + `scripts/verify.sh`; performance table in UCA docs not re-measured in this pass.  
- Mutable metadata (stars, forks, contributors, releases, activity, license) checked 2026-12-01 where accessible; not all available.  
- No formal legal advice; no dependency scanner; no security scan of candidate repos.  
- No application source changes; no tests modified; no fixtures regenerated for app changes; no commits made.
