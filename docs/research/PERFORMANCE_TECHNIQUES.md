# Performance techniques for UCA Engine

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Research date:** 2026-12-01. **Scope:** CPU, SIMD, native extensions, WebAssembly, Web Workers, SharedArrayBuffer, sparse/chunked grids, GPU acceleration, rendering, memory, and benchmarking. This is an evidence review, not an implementation change. No application source code was modified.

## 1. Evidence policy

Evidence classes used here:

- **Verified fact:** read from local UCA source, local UCA documentation, an official external repository, an official document, or a package registry entry. Source-level claims are recorded with paths or URLs where available.
- **Project-author claim:** a benchmark or feature claim published by the project itself. Not independently re-run unless explicitly stated.
- **Independent measurement:** a third party measured and reported methodology. Not re-run unless explicitly stated.
- **Own engineering assessment:** applicability to UCA Engine inferred from verified UCA semantics and the external evidence. It is not a benchmark.
- **Not verified / Unknown:** evidence unavailable or not checked.

A performance claim is only usable when the workload, hardware, versions, rendering mode, output equality, and methodology are identifiable. No external benchmark is presented as a UCA Engine measurement. No GPU or worker speedup is assumed for UCA. UCA's semantics are normative, especially update order and PRNG draw order; any optimization that changes observable output is rejected or must be a separately versioned semantic mode. See local `docs/SEMANTICS.md`, `docs/ARCHITECTURE.md`, and `docs/PERFORMANCE.md`.

## 2. Current UCA Engine baseline

### Verified execution and memory model

- **Python:** synchronous steps use NumPy vectorization. The padded grid is built with boundary mapping and neighbor accumulation; slices are summed into counts. Sequential updates visit cells in row-major order and immediate writes are visible; random first applies a Mulberry32 Fisher-Yates shuffle descending swap `j=floor(random*(i+1))`. See `python/uca_engine/core/simulation.py`, `python/uca_engine/core/grid.py`, `python/uca_engine/rules/`, `python/uca_engine/core/rng.py`, and `docs/SEMANTICS.md`.
- **TypeScript:** synchronous path is separate from scalar `cellValue`; output is staged in a work buffer. Typed arrays are used (`Int32Array` or `Float32Array`). Sequential/random scalar updates run on a clone and expose immediate writes. See `web/src/simulation/simulation.ts`, `web/src/simulation/rules.ts`, `web/src/simulation/rng.ts`, `web/src/simulation/grid.ts`.
- **Cross-language exactness:** int32 models are byte-exact on the verified fixtures. Continuous/float32 models agree within `1e-6`, not bit-exact, because accumulation order can differ. Sequential/random are not claimed to be byte-identical across Python and TypeScript; `docs/PERFORMANCE.md` says to compare only within same mode, and local docs/AGENTS warn sequential/random parity is only within same mode. Shared fixture gate passed on 2026-12-01 (`scripts/verify.sh`, 201 Python + 93 web tests).
- **PRNG:** Mulberry32 exact 32-bit wrapping; seed `0`; `random() = uint32 / 2**32`. Draw order is normative. Stochastic synchronous rules draw full-grid arrays in fixed row-major order. Sequential/random ordering can change random consumption; no reordering optimization is semantics-preserving without changing output. See `python/uca_engine/core/rng.py`, `web/src/simulation/rng.ts`, `shared/fixtures/rng_consumption.json`, `docs/SEMANTICS.md`.
- **Memory cap:** `MAX_CELLS = 1 << 24` (16,777,216 cells). Dense `int32` or `float32` cells are 4 bytes each; padding for neighborhoods adds memory. History snapshots copy grids; `history_limit` defaults to 64 in both engines and is configurable (no source hard cap), so memory scales with `history_limit × cells × 4` bytes before overhead. No sparse representation. See `python/uca_engine/core/spec.py`, `python/uca_engine/core/simulation.py`, `web/src/simulation/simulation.ts`, `web/src/rendering/renderer.ts`.
- **Rendering:** web uses Canvas 2D `ImageData` backed by a `Uint32Array`, one `putImageData`, not WebGL/WebGPU. 3D renders a 2D slice (`z=0` path in verified source). `requestAnimationFrame` is separate from simulation rate. No rendering inside Python simulation core; optional Matplotlib visualization is separate. See `web/src/rendering/renderer.ts`, `web/src/components/`, `python/uca_engine/visualization/`, local `docs/ARCHITECTURE.md`.
- **Workers:** `web/src/workers/` exists but no established worker simulation implementation is present in verified source. UCA docs list Web Worker offload as designed, not shipped. No GPU path exists. No SharedArrayBuffer requirement. No COOP/COEP headers are required by current UCA. See local `docs/PERFORMANCE.md`, `docs/ARCHITECTURE.md`, `docs/TECH_STACK.md`, `web/vite.config.ts`, `web/verify.cjs`.

### Current UCA measured performance (project-local, not reproduced in this research pass)

Source: local `docs/PERFORMANCE.md`, generated with `python/.venv/bin/python scripts/bench.py`. Host recorded in doc: Linux x86_64, Python 3.14.4, NumPy 2.5.5. Method: 3 warm-up steps, then timed steps, `mean` over all timed steps, seeded random fill, population recorded, no GPU. Absolute values vary with CPU, thermal state, NumPy build; no estimates. The following reproduces the published table; it is **not** a new independent measurement by this research task.

| case | cells | mean ms/step | p95 ms | steps/s | Mcells/s | population |
|---|---:|---:|---:|---:|---:|---:|
| life/120x80 | 9,600 | 0.65 | 0.59 | 1,533 | 14.7 | 753 |
| life/400x300 | 120,000 | 1.81 | 2.63 | 553 | 66.4 | 13,689 |
| life/1000x1000 | 1,000,000 | 25.5 | 31.9 | 39 | 39.2 | 179,186 |
| life/120x80 sequential | 9,600 | 194 | 417 | 5.1 | 0.05 | 3,701 |
| brian/400x300 | 120,000 | 4.11 | 5.46 | 243 | 29.2 | 6,877 |
| forest_fire/400x300 | 120,000 | 392 | 661 | 2.5 | 0.31 | 32,619 |
| rock_paper_scissors/400x300 | 120,000 | 2.12 | 2.73 | 472 | 56.6 | 120,000 |
| cyclic/200x200 | 40,000 | 2.92 | 3.91 | 342 | 13.7 | 40,000 |
| lenia/100x100 | 10,000 | 10.6 | 13.0 | 94 | 0.94 | 1,790 |
| rule110/1x40000 | 40,000 | 0.27 | 0.37 | 3,765 | 151 | 22,586 |

Findings stated by UCA's own doc, supported by table shape: synchronous vectorized Life is ~39-66 million cell-updates/s; one million Life cells ~25 ms ~39 steps/s; neighborhood size matters. Lenia radius-13 Moore has 729 offsets; 10,000 cells at 10.6 ms cost more than 100,000-cell Life at 1.81 ms. Sequential ~300x slower than synchronous at 120x80 because immediate visibility cannot be vectorized without changing semantics. Stochastic rules have extra full-grid random arrays; forest-fire PRNG order is normative. `docs/PERFORMANCE.md` calls sequential "~300x slower" for that case, not a universal constant.

### UCA-declared non-optimizations

`docs/PERFORMANCE.md` lists these as not implemented at v0.1.0, expected payoff ordered, none measured as adopted:

1. Precomputed neighbor index tables for sequential/random; static shape + boundary. Expected 3-10x on that path per UCA doc, not independently measured.
2. Sparse active-set tracking; likely useful for sparse Life-like grids but would change memory behavior and must preserve random draw order for stochastic rules.
3. Web Worker offload; would not make stepping faster, but would stop long steps from blocking paint. Designed not built.
4. WebGL rendering; current Canvas 2D ImageData is already direct; only matters for canvases far larger than 2^24 cap.

## 3. CPU optimization techniques

### Semantics-preserving techniques

| Technique | What it does | Workload suitability | Memory | Implementation risk | UCA assessment |
|---|---|---|---|---|---|
| Contiguous typed arrays | Row-major `Int32Array`/`Float32Array`, `int32`, `float32`; avoids object arrays. | Dense 1D/2D/3D; all rules. | Predictable `4*cells`; no object overhead. | Low. | Already current. Keep. |
| Double buffering | Read source, write destination, swap; no in-place hazards. | Synchronous rules. | 2 buffers plus padding; history separate. | Low. | Already current in spirit; verify no alias. Sequential uses cloned work buffer. |
| Vectorization / SIMD-friendly loops | Contiguous loops; counts; no per-cell branches; use compiler auto-vectorization or explicit SIMD. | Synchronous discrete; fixed neighborhoods; stochastic if random draw order unchanged. | Temporary count buffers. | Medium. | NumPy already. Explicit SIMD only after profiling. Do not reorder random draws. |
| Bit-packed grids | 1 bit/cell for binary states; 64 cells/word. | Synchronous binary CA; especially large sparse Life. | ~1/32 of int32 plus padding; more code. | High for arbitrary neighborhoods, boundaries, float, stochastic, expression. | Future optional backend for `states=2`, `synchronous`, discrete; not default. External `lemire/SIMDgameoflife`, `sysl-lang/automata`, `RyanJK5/GOLDE`, `mikolajlubiak/physics_automata` evidence; licenses differ. |
| Bitboard neighborhood tricks | Word-level bit operations; GPU 4x4 texel packing. | Binary Life-like; fixed 3x3. | Compact. | High; boundary and custom offsets complex. | Reimplement only for narrow mode. `piellardj/game-of-life-webgl` no-license technique; `lemire/SIMDgameoflife` no license; not copy. |
| Cache blocking / tiling | Process blocks with halo to reduce cache misses. | Large dense grids; fixed neighborhood. | Halo memory; extra code. | Medium. | Candidate after profiling; no UCA implementation. |
| Precomputed neighbor index tables | Resolve boundary once for shape + offsets. | Sequential/random; repeated steps. | `cells * offsets * int32`; can be large. | Medium; memory may hurt. | UCA lists not implemented; evaluate only for sequential/random. Synchronous NumPy padding may already win. |
| Avoid allocations | Reuse scratch buffers; preallocate padding, counts, order arrays, random arrays. | Steady-state stepping. | Reuses memory. | Medium; alias hazards. | Good after profiling; preserve order. |
| Reduce copying | Avoid full history copy if not needed; but sequential reads original until write; random draws consume same PRNG. | Performance only; history needs snapshots. | Lower memory. | Medium. | Do not remove history semantics. |
| Sparse active sets | Track cells/neighbors that can change. | Sparse Life-like; many dead cells. | Set/chunk overhead. | High; not safe for stochastic normative draw order. | Future separate mode or only when output equality and RNG order proven. UCA lists not implemented. Golly HashLife separate. |
| Runtime rule specialization | Compile safe expression AST once; fast-path known rules. | Expression rules; repeated steps. | Small. | Medium. | UCA already parses expression; avoid eval; verify parity. Golly RuleLoader / data-driven rules reference. |
| Native extensions | C/C++/Rust extension for hot loop. | CPU-bound dense loops. | Native builds. | High; platform matrix; ABI. | Not needed currently; NumPy baseline strong. Research only. No dependency adoption without license review. |
| WebAssembly | Compile core to WASM; typed linear memory. | Browser; predictable memory; CPU. | Separate WASM + JS wrapper; no GC. | High. | Last resort after profiling; then rerun fixtures in browser; not current. `MaxBittker/sandspiel` MIT WASM precedent; `dhool/cellular-automata` WASM measured project claim; no SAB requirement necessarily. |
| Web Workers | Move simulation off UI thread. | Large steps; UI responsiveness; independent sims. | Message/copy or SAB. | Medium-high. | Recommend first performance backlog item for UI responsiveness; not claimed faster. See section 5. |

### NumPy / SciPy / Numba / native Python

- **Verified UCA dependency:** Python requires NumPy >=1.26; no SciPy/Numba/Cython/PyTorch/JAX/CuPy in UCA baseline. `pyproject.toml` optional viz uses Matplotlib. 
- **SciPy `ndimage.convolve` / `correlate` / `convolve1d` / `convolve2d`:** useful technique for neighbor counting. But UCA requires custom offsets, four boundary modes, sequential updates, stochastic draw order, scalar rule parity. A SciPy replacement must match `dead`, `periodic`, `reflective`, `clamp`, offset lexicographic order, and exact float accumulation within `1e-6`. Not a drop-in. `ndimage.convolve2d` in external Lenia is source evidence; not UCA adoption. No UCA dependency change recommended.
- **Numba:** JIT acceleration for Python loops; would need second implementation proving fixture parity. Numba's random API differs from Mulberry32 and must not be used for normative stochastic rules unless PRNG is reimplemented. No adoption recommended currently. Evidence class: own assessment; no UCA benchmark.
- **CuPy / GPU NumPy:** drop-in-ish GPU arrays; PRNG and float ordering differ; sequential/random not safe. Future benchmark only for synchronous large-grid rules. No current adoption. `CuPy` MIT active; not inspected deeply in Lane D; no UCA claim.
- **Cython / C / Rust:** native speed possible but adds build complexity; no evidence current NumPy bottleneck warrants. Keep research.

## 4. High-performance grid representations

### Comparison

| Representation | Workload suitability | Memory cost | Complexity | Random access | Implementation risks | UCA integration strategy |
|---|---|---|---|---|---|---|
| **Dense arrays** (`Int32Array`, `Float32Array`, NumPy `int32`, `float32`; Python padded copy) | Universal; 1D/2D/3D; arbitrary rules; stochastic; expression. | 4 bytes/cell + padding + 2nd buffer + history. | Low. | O(1). | Memory at cap; padding cost. | **Current. Keep.** |
| **Bit-packed** (64 cells/word; Uint32 pairs; 4x4 texel packing variants) | Binary synchronous; Life-like; sparse. | ~1/32 int32 + metadata. | High for custom neighborhoods. | Word + bit; boundary harder. | PRNG order, dead background, float N/A, sequential. | Narrow optional backend; not default. |
| **Sparse coordinate maps** | Mostly empty; unbounded; Life-like; Golly-style. | O(live cells); overhead per entry. | High. | Hash lookup. | Normative dense grid + random draws; output order; boundaries; rendering. | Separate sparse mode; not current. Research Golly HashLife. |
| **Chunk-based grids** | Large/infinite; locality; streaming; distributed. | Chunk overhead; halo. | High. | Chunk + local. | Synchronization at halos; random order; serialization. | Future large-scale research; not current. Golly uses sparse structure; WebGPU chunk demos. |
| **Tiled buffers** | Cache; GPU; halo; OffscreenCanvas. | Tile + halo. | Medium-high. | Tile lookup. | Boundary across tiles; deterministic reduction order. | CPU profiling then GPU; no current. |
| **GPU textures / storage buffers** | Synchronous; large; numeric. | GPU memory; readback. | High. | Texture fetch / storage read. | Deterministic order; float; boundary; no sequential. | Future synchronous backend only. Vivarium `u32` grid + `newIds`, gpu-io ping-pong, WebGL packing, GOLDE packed texture evidence. |
| **Double buffering** | Synchronous; rendering. | 2x. | Low. | O(1). | Alias; order. | Already; keep. |
| **Ring buffers / cyclic shifts** | Periodic-only; sliding window. | Reuse. | Medium. | Rotated. | UCA has 4 boundaries + custom offsets. | Not recommended. |
| **Incremental updates / dirty tracking** | Sparse change; rendering. | Tracking sets. | Medium-high. | Sparse. | Cannot skip stochastic full-grid draws. | Rendering dirty optional; simulation only with proof. |

### Grid details from UCA

- Boundaries exactly `periodic`, `dead`, `reflective`, `clamp`. Python NumPy pad modes: `wrap`, `constant`, `symmetric`, `edge`. TypeScript resolves indices with floored modulo, reflective repeated loop, clamp, etc. `dead` uses background. Custom offsets sorted lexicographic excluding zero; max 4096 offsets. See `docs/SEMANTICS.md`, `python/uca_engine/core/grid.py`, `web/src/simulation/grid.ts`.
- Neighborhood size multiplies work. A radius-13 Moore Lenia has 729 offsets; no GPU claim; local measurement shows cost. Large custom neighborhoods favor precomputation/contiguous access; not asymptotic change. 
- Precision: discrete int32 exact; continuous float32 tolerance 1e-6. Python `json.loads` **accepts** non-finite `NaN`/`Infinity` tokens and validation is not a full JSON Schema evaluation, so non-finite JSON is not reliably rejected; do not claim otherwise. Expression parser maps division-by-zero to 0; shared fixtures; no fast-math without parity. 
- History: snapshot memory scales with `history_limit` (default 64) × cells × bytes plus arrays; `step_back` restores grid/generation but not PRNG state (verified UCA behavior; note for reproducible replay). For branching/undo, see `ARCHITECTURE_DEEP_DIVE.md`; snapshot vs delta vs replay. No app change.

## 5. Web Worker architecture

### Current UCA state

No shipped worker protocol. `web/src/workers/` exists; docs say designed not implemented. Main thread owns grid; renderer reads `simulation.grid`; stepping is synchronous in main thread. No SharedArrayBuffer. No COOP/COEP. See `docs/ARCHITECTURE.md`, `docs/PERFORMANCE.md`, `web/src/rendering/renderer.ts`, `web/vite.config.ts`. Any worker work must preserve `docs/SEMANTICS.md` and fixture gate.

### Recommended future architecture for UCA

**Single dedicated module worker per simulation**, not a pool for one grid. Main thread sends commands; worker owns mutable grid, PRNG state, history, scheduling. Renderer receives transferable snapshots. Keep simulation pure with respect to UI.

Minimal protocol:

- `init(model, shape, seed, initialization, historyLimit)` -> `ready`.
- `step(n)` -> `snapshot` + `stats` + `generation`. Batch N steps per message to reduce overhead.
- `setRunning(true/false)`, `pause`, `resume`, `reset`, `clear`, `randomize`, `stepBack`, `setCell`, `applyPattern`, `loadModel`, `save`.
- `cancel` token: cooperative cancellation; worker checks between cells/steps; cannot preempt synchronous JS inside a long `step` unless steps are chunked. Main thread can `worker.terminate()` for hard cancel and recreate.
- `snapshotBuffer` transferable `ArrayBuffer`; optional `historyBuffer`; request `renderMode` (full / dirtyRect / slice). Avoid sending model JSON every frame. Version `requestId`/`seed` for reproducibility. 
- Errors structured `{code,message,path}` as current UCA `SpecError`, not string-only.

### Buffer ownership

- **Transferable ArrayBuffer:** zero-copy handoff; sender loses access. Reuse ping-pong buffers: worker posts buffer to main, main returns `RECLAIM_BUFFERS` or `releaseBuffer`. `HexLife` public code uses buffer recycling (project source evidence; not UCA measurement).
- **Copy:** simplest; `structuredClone` cost; safe. Start here for correctness; optimize only after measuring. 
- **SharedArrayBuffer:** shared memory; `Atomics`. Requires **cross-origin isolation**: `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Embedder-Policy: require-corp`, and secure context; browser support checks; `crossOriginIsolated`. Deployment headers/security implications. Not required for basic UCA. Do not recommend without profiling proving copy cost dominates and ability to set headers. 
- **State ownership:** do not share mutable grid between worker and renderer without SAB + careful `Atomics`. Keep single-writer; snapshots immutable after transfer.
- **Worker pool:** only for independent simulations (batch sweeps), not one synchronous dense grid, unless tiling proves output-preserving. UCA experiments can parallelize seeds/sweeps at outer layer with careful no shared write scope. 
- **Cancellation:** `AbortController`-like message; worker can't process `cancel` while running sync `step`; chunk steps; `terminate` for hard stop. 
- **UI responsiveness vs speed:** Worker does not reduce total work; it prevents blocking paint. UCA `docs/PERFORMANCE.md` says this. Batched steps reduce message overhead. 

### External verified worker examples

- **HexLife**: canonical repository **not found** — `chirs/hexlife` and `a-statefull/HexLife` both return 404 (2026-12-03). The earlier worker-transfer/recycling description cannot be attributed to a current canonical source; do not cite or copy it. 
- **cazala/automata** (MIT `cazala/automata`, pushed 2026-05-26 in Lane B check; name `@automata/web` on npm? "Not verified" for npm current): worker for cloud shaders; `{ rebuild }`, `{ params }`, `{ span }`, `{ framebuffer }`; transferable framebuffer; `MAX_STEPS_PER_FRAME=64`; no simulation worker; no COOP/COEP. Source `packages/web/src/worker.ts`, `app.tsx`. 
- **LifeLab** (`williamyang98/JavascriptLife`, no license, pushed 2025-12-17): module worker 1:1; `transferableWorld`/`transfer`; no pool; no SAB. 
- **chirs241097/LifeGame** (`LifeGame-JS`, MIT, pushed 2025-12-01): `postMessage` grid + style + boundary; no transfer list, no SAB, no cancel. 
- **AlexDaProgrammer/cellarium** (`@cellarium/web`, MIT, pushed 2025-11-30): no worker; Canvas2D `OffscreenCanvas` + `drawImage`; author claim 2-4 ms at 500x500 total, 12 ms budget; not independently rerun. 
- **dhool/cellular-automata** (MIT `dhool/cellular-automata`, pushed 2026-03-04): WASM main-thread; no SAB; author claims ~100 FPS Life 200x200 and ~50 FPS 500x500 sequential random in Chrome Linux; not independently rerun. 
- **chopikus** (`chopikus/cellular-automata`, no license, pushed 2026-04-04): infinite chunked grid + HashLife + web worker; transfer costs measured by author; no license. 
- **gpu-io** author says WebGPU planned not delivered; worker separation not SAB. `gpujs` CPU fallback; `MaxBittker/sandspiel` raw pointer WASM no worker requirement. 

### Scheduling and state synchronization

- Keep deterministic scheduler in worker; batch steps; run at simulation rate independent from `requestAnimationFrame`; don't let rendering backpressure change PRNG draws. 
- History snapshots owned by worker; render snapshots separate; `step_back` restores grid not PRNG in current UCA; for reproducible replay store `{grid, rngState, generation, order}` or replay from initial. 
- Don't mutate model JSON in worker without posting back; keep spec strict. 

## 6. GPU acceleration

### When it is appropriate

GPU can help **synchronous**, dense, data-parallel rules on large grids. It is not appropriate for **sequential** immediate-visibility or **random** order unless ordering/output semantics are changed explicitly. It does not automatically speed small grids; transfer, dispatch, pipeline, readback, and shader compilation overhead can dominate. Current UCA has no GPU. No UCA GPU benchmark exists. External numbers below are project-author claims unless marked independent.

### GPU approaches

| Approach | Fit for UCA synchronous semantics | Deterministic concerns | External evidence | License / integration note |
|---|---|---|---|---|
| **WebGPU compute shaders** | Strong candidate for synchronous dense rules; storage buffers; `dispatchWorkgroups`; ping-pong `u32/f32`. Workgroup sizes 64/128/256; overhang guards. | Atomic order nondeterministic; no cross-invocation sync in shader; integer exact possible; float reduction order differs; PRNG draw order must be explicit (e.g. per-cell seed/counter) not implicit order. Current UCA Mulberry32 full-grid order cannot be blindly mapped. | `WonderYard/vivarium` MIT TypeGPU/WGSL, `u32` grid + `newIds`, wrapping, workgroup overhang, seeded mulberry32 in shader, device-loss recovery; `dawidgorny/webgpu-cca` MIT; `cazala/automata` WebGPU-only; `Ne0nWinds/WebGPU-Cellular-Automata` no license. | Vivarium source-level reference; verify `GPUBuffer` sizes, `MAX_STORAGE_BUFFER_BINDING_SIZE`, browser support. No adoption yet. No SAB/COOP/COEP requirement in Vivarium. |
| **WebGL compute-ish** | Fragment shader ping-pong; render to texture; sampling. | Float texture precision; `float16`; boundary `WRAP`/`CLAMP`; no true compute; shader recompilation. | `amandaghassaei/gpu-io` MIT WebGL2/WebGL1 `GPUComposer` `GPULayer` `GPUProgram`, `numBuffers=2`, typed layers, `float16` polyfill, `WRAP`/`FILTER` polyfill, GLSL3->GLSL1; `piellardj/game-of-life-webgl` no license 4x4 packing 16x VRAM; `thi-ng/umbrella` Apache-2.0 `webgl-game-of-life`. | gpu-io dormant 2024; no CA benchmark; reimplement no-license technique only. |
| **CUDA** | Native GPU synchronous; dense; multi-GPU possible. | `__global__`; no cross-block sync; atomics; reduction; `cudaMemcpy`; PRNG; float; `cudaDeviceSynchronize`; exactness. | `bryanoliveira/cellular-automata` MIT C++17 CUDA + OpenMP + OpenGL; **independent-ish methodology reported in project**: 13,500^2=182.25M cells; rendering on/off; 1000 gens p=.5; 32^2..4096^2; RTX3080; 200MB RAM/8.5GB VRAM; up to 627x vs single-core GPU vs single-core CPU; **not re-run**; no tests/CI; author claim not UCA. `FLAMEGPU2` CUDA but AGPL; `gpu-life` CUDA. | Browser UCA not CUDA web. Native offline optional; not current. Avoid AGPL. |
| **OpenCL** | Portable GPU/CPU; kernels; buffers. | Determinism; platform quirks; no OpenCL->JS in browser. | `Golly Ready` GPL-3.0-only `RD` OpenCL runtime text rules; `GPU-Cellular-Automata` GPL-3.0 CUDA/OpenCL paper package; `OpenCL CA` etc. | Not UCA web; license review. |
| **WASM + GPU** | WASM CPU + WebGPU/WebGL separate. | Not GPU itself. | `MaxBittker/sandspiel` MIT Rust->wasm + WebGL; `thi-ng/umbrella` Apache. | WASM CPU first; GPU later. |
| **SIMD** | CPU SIMD; AVX2; SSE; WebAssembly SIMD. | No random order changes; binary bit tricks; boundary. | `lemire/SIMDgameoflife` no license AVX2 bit-per-cell author claims 25x vs scalar; `sysl-lang/automata` ISC; `mikolajlubiak/physics_automata` AGPL; `vivarium` not SIMD. | Reimplement technique; no copy without license; no UCA claim. |
| **CPU cache tiling** | Cache locality; halo. | Deterministic reduction order. | Own assessment; Golly quadtree; GPU chunking. | Cheaper than GPU; profile. |
| **Sparse / HashLife** | Sparse/unbounded Life-like. | Incompatible with current normative dense PRNG/draw order and four boundaries. | `Golly` HashLife sparse; `GOLDE` MIT C++23 HashLife; `johnhw/hashlife` MIT; `gpujs` not CA. | Separate engine/mode; not current UCA synchronous contract. |

### Determinism rules for any GPU backend

1. Prove output equality against Python, TypeScript, and naive reference on shared fixtures before claiming acceleration. int32 byte-exact; float32 `1e-6`; no reordering for sequential. 
2. Use integer atomics only if final reduction is order-insensitive; for UCA, don't reduce in nondeterministic order. 
3. Don't replace Mulberry32 with GPU RNG unless draw order is redefined and shared fixtures regenerated under contract change. Vivarium's in-shader mulberry32 is evidence for GPU CA, not UCA parity. 
4. Handle workgroup overhang; storage buffer bounds; boundary mapping; background; endianness; no `fast-math`. 
5. Avoid nondeterministic scheduling; don't rely on `requestAnimationFrame` timing for semantics. 
6. Keep history/render readback separate; don't read back every cell every frame unless needed. 

### Browser support / deployment

- **WebGPU:** `navigator.gpu.requestAdapter`, `requestDevice`, shader compilation, `device.lost` recovery, `GPUBuffer`, storage vs uniform, `maxStorageBufferBindingSize`, browser support matrix; not available everywhere; no UCA fallback currently; CPU fallback needed. `gpu-io` has WebGL fallback; `vivarium` WebGPU-only; `gpujs` has CPU fallback. 
- **WebGL2:** `EXT_color_buffer_float`, renderable floats, `R32F`, `RG32F`, `RGBA32F`, `float16`, texture size; WebGL1 fallback; no COOP/COEP requirement unless SAB separately. 
- **OffscreenCanvas:** worker rendering; not required for WebGPU compute; not current UCA. 
- **No GPU path in UCA; no GPU benchmark; no license adoption.** 

## 7. WebAssembly

- **Fit:** CPU fallback; linear memory; no GC; browser + Node; can accelerate integer loops. Not a substitute for semantics; not automatically faster than NumPy for vectorized Python; not current. 
- **Examples:** `MaxBittker/sandspiel` MIT Rust `wasm-pack` + `wasm-bindgen`, raw `cells()` pointer + `tick`, WebGL; `dhool/cellular-automata` MIT WASM C++ + WebGL + `simdjson`, author measured; `sysl-lang/automata` ISC; `mikolajlubiak/physics_automata` AGPL Emscripten. 
- **UCA strategy:** don't add fourth implementation without need. If adopting, generate WASM from same Rust/C source, keep `docs/SEMANTICS.md`, run same fixtures, no normative PRNG change, no license copy. 
- **No SharedArrayBuffer requirement for WASM memory unless sharing with worker/render; then COOP/COEP.** 

## 8. Incremental rendering, viewport, sparse rendering

- **Current:** one `ImageData`/`Uint32Array` + one `putImageData`; palette; full canvas redraw. Simulation full pass. 
- **Optional rendering optimizations:** dirty rects; only redraw changed cells; offscreen layer; viewport culling; zoom/pan caching; high-DPI `devicePixelRatio`; 3D slice only; don't conflate simulation speed with display speed. 
- **Canvas 2D vs WebGL/WebGPU:** Canvas 2D already good at cap. WebGL/WebGPU matters if canvas huge, rendering huge sprites, or GPU compute; not proven for UCA. `piellardj` packing, `AlexDaProgrammer` `OffscreenCanvas`, `thi-ng`, `gpu-io`, `vivarium`. 
- **No rendering claim in Python bench; web not measured in this research.** 

## 9. Sparse-grid and infinite-grid simulation

- **Golly** GPL-2.0-or-later: sparse unbounded; HashLife; `lifealgo`, `hlifealgo`, `RuleLoader`, 256-state; `bgolly`; pattern I/O; author claim huge speedups; not UCA-compatible license for copying; research reference. Source SourceForge. 
- **GOLDE** MIT C++23: Life-only canonical quadtree DAG; caches; 8x8 table; torus; `stop_token`; single draw call; CI; no general UCA. 
- **chopikus** no license: infinite chunked; HashLife; no copy. 
- **UCA:** dense `periodic` can emulate infinite torus only on finite shape; not truly unbounded; cap 2^24; no sparse. 
- **Recommendation:** do not adopt sparse for v0.1.0. If needed, separate `SparseEngine` preserving UCA model schema but explicitly non-normative draw order / boundary semantics, with new contract. 

## 10. Simulation history and rendering synchronization

For UCA current history see `docs/SEMANTICS.md`, `python/uca_engine/core/simulation.py`, `web/src/simulation/simulation.ts`. History defaults to 64 snapshots (`history_limit`, configurable; no source hard cap); `step_back` restores grid/generation; PRNG not restored. For deeper analysis, see `ARCHITECTURE_DEEP_DIVE.md` section history. Performance tradeoffs: snapshots simple, memory; deltas complex; deterministic replay stores seed + inputs + order + rule + version; branching requires snapshot at branch. Not implemented beyond current. No app change. 

## 11. Benchmark methodology

### Required for UCA claims

1. **Correctness first:** output equality vs reference/fixtures before timing. int32 byte-exact; float32 tolerance; no comparing different update modes or different random draws. 
2. **Fixed workload:** model JSON, shape, seed, initialization, rule params, history on/off, rendering on/off, update mode, Python/web, NumPy/runtime versions. 
3. **Warm-up:** current UCA 3 warm-ups; external methods vary. 
4. **Repetitions:** report min/median/mean/p95; no single-run claims. Current UCA table reports mean + p95. 
5. **Steps:** fixed timed steps; don't include construction if reporting step time; report setup separately. 
6. **Cells:** `cells * steps`; Mcells/s; include neighborhood size; memory. 
7. **Hardware:** CPU model, GPU model, RAM, browser, OS, WSL2 if relevant; thermal; no extrapolation. Current UCA table hardware recorded in doc. 
8. **No GPU comparison unless measured:** separate simulation time vs transfer/readback vs render. 
9. **Rendering separate:** simulation-only vs render; `bryanoliveira` explicitly renders on/off. 
10. **No fabricated numbers:** mark project-author claim vs independent vs not verified. 

### External benchmark methodology evidence

- **UCA `scripts/bench.py` + `docs/PERFORMANCE.md`:** verified; 3 warmup; mean; p95; no GPU; traceable population. 
- **TesseraGrid `docs/performance.md`** (MIT): competitors CAELESTIS/GoLStudio/TesseraGrid; warmup; 100 measured; Win11; i7-14700K; SemVer; source author claim not re-run. 
- **bryanoliveira/cellular-automata** MIT: `scripts/benchmark.sh`, `data/`, `.cu`; rendering on/off; p; sizes; explicit hardware/memory; author claim not re-run. 
- **gerzin C++** MIT: Google Benchmark `bench/`, `docs/results/benchmarks_results.pdf`, OpenMP/FastFlow/CUDA; canonical uncertainty; not re-run. 
- **GPU-Cellular-Automata** GPL-3: canonical `dcagigas/GPU-Cellular-Automata`; CUDA source + README + paper DOI `10.1016/j.simpat.2022.102519`; the earlier `measurements/`, `tests/`, `examples/`, and `ca_cuda` tree claims are **not present** in the current repository (2026-12-03). Peer-reviewed packet-coding claim; not re-run. 
- **`lemire/SIMDgameoflife`** no license: blog methodology 10000x100 0.02s; no license; not re-run. 
- **`SakanaAI/digital-ecosystem`** MIT: throughput ~15x claim on Mac M4; no repo benchmark harness in tree; not re-run. 
- **CAX MIT**: ICLR 2025 `benchmarks/`, `tests/`; author claim up to 2000x; an alleged independent Feb 2025 CPU/GPU Life/Lenia/Forest Fire ~8x GPU result has **no cited URL or reproducible artifact in this dossier** and is `UNVERIFIED`; not re-run; semantic differences possible. 
- **`dhool` WASM, `cellarium`, `vivarium`, `GOLDE`, `gpu-io`:** author claims; not independently rerun. 

### Reproducing current UCA numbers

```bash
cd /home/hype/projects/universal-cellular-automata
python/.venv/bin/python scripts/bench.py
scripts/verify.sh  # correctness gate, rewrites generated fixtures byte-identical
```

No app source modified by this research. 

## 12. Practical recommendations for UCA Engine

1. **Don't optimize before profiling.** Current verified gate and UCA table show vectorized dense NumPy is strong. 
2. **First worker:** dedicated module worker + transferables + batching + cancellation + reused buffers; no SAB; no pool; keep semantics. 
3. **Then grid optimization:** precomputed neighbor indices for sequential/random; cache blocking; avoid allocation; prove equality. 
4. **Sparse/History:** sparse active-set separate; reduce history memory; deterministic replay. 
5. **GPU optional:** WebGPU synchronous backend only after CPU baseline and parity; no sequential GPU; no SAB unless headers. 
6. **Rendering:** keep Canvas2D; add dirty/offscreen/viewport after measuring; no WebGL requirement. 
7. **Avoid:** changing PRNG, reordering stochastic draws, silently reducing precision, parallel sequential, unlicensed copying, WASM/GPU before parity. 
