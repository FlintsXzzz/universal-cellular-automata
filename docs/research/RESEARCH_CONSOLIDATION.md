# Research consolidation — verified UCA baseline and corrected landscape

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Consolidation date:** 2026-12-03  
**Purpose:** replace the conflicting parts of the original dossier with one evidence-backed reference. This document does not implement anything, does not select a license, and does not treat external projects as approved dependencies.  
**Evidence rule:** a claim is `VERIFIED` only when it was checked against a primary source in this pass; `PROJECT_REPORTED` means the project says it but this review did not reproduce it; `UNVERIFIED` means no adequate source was found; `UNKNOWN` means the evidence is insufficient to decide.

## 1. Verified UCA baseline

UCA is a cellular-automata platform where the model is data, not code. One normative contract is implemented in Python/NumPy and TypeScript/typed arrays, with a naive Python reference used to generate shared fixtures.

| Area | Verified state | Evidence |
|---|---|---|
| Normative contract | `docs/SEMANTICS.md` v1.0 | Document read; version string |
| Python package | `uca-engine` 1.0.0, Python ≥3.10, NumPy; CLI `python -m uca_engine.cli` | `python/pyproject.toml`; CLI source |
| Web app | React 18 + Vite 5 + TypeScript strict; Canvas2D | `web/package.json`; `web/src/` |
| Model fields | `dtype` (`int32`/`float32`), top-level `background`, `boundary` string, `rule`, `initialization`, `defaultSize` | `shared/schemas/model.schema.json`; `python/uca_engine/core/spec.py` |
| Validation | Strict cross-field checks; `additionalProperties:false` only at top level and in `neighborhood`; runtime is not a full JSON Schema engine | Schema + validator source |
| Dimensions | 1D/2D/3D dense; shape order `[depth,height,width]` internally | `docs/SEMANTICS.md`; grid source |
| States | 2–65536; max cells `2^24`; max offsets 4096 | `spec.py`; schema |
| Rules | 13 types: life, generations, elementary, totalistic, cyclic, majority, immigration, stochastic_fire, excitable, epidemic, vegetation, continuous, expression | Rule registry |
| Update modes | `synchronous`, `sequential`, `random`; immediate visibility for the latter two | `docs/SEMANTICS.md`; simulation source |
| Boundaries | `periodic`, `dead`, `reflective`, `clamp` | `docs/SEMANTICS.md`; grid source |
| PRNG | Mulberry32, exact 32-bit, seed 0; draw order normative; no OS randomness | `rng.py`; `rng.ts`; RNG fixtures |
| PRNG reset | `reset`, `clear`, `randomize`, `step_back` do **not** restore/reseed the PRNG; `randomize` consumes draws | `simulation.py`; `simulation.ts` |
| Expression bindings | `s`, `n`, `t`, `x`, `y`, `z`, `g`; function `r()`; constants `pi`, `e`; `n` = neighbours equal to 1; `t` = neighbour sum | `docs/SEMANTICS.md` §5.11; both evaluators |
| History | Snapshot history; `history_limit` default 64, configurable, no source hard cap; `step_back` restores grid/generation only | `simulation.py`; `simulation.ts` |
| Serialization | Model/grid/generation/stats snapshot; no history, RNG state, seed provenance, or replay log | `to_dict`/`toDict` source |
| Rendering | Canvas2D `ImageData`/`Uint32Array`; 3D renders a 2D slice; no WebGL/WebGPU/worker rendering | `web/src/rendering/` |
| Worker | Directory exists but is empty; no offload | `web/src/workers/` |
| Tests | Last recorded run 2026-12-01: 201 Python, 93 web, 11 web files, fixtures byte-identical, 7 gates green | `scripts/verify.sh` result recorded in dossier; **not re-run in this pass** |
| Performance | Single-threaded dense; project-local bench table; no independent reproduction | `docs/PERFORMANCE.md`; `scripts/bench.py` |
| License | **Unknown / no license found**; no root license file, no package license field | Repository root; `pyproject.toml`; `package.json` |

### Baseline qualifications

- “Cross-engine agreement” means synchronous int32 fixtures are byte-exact and float32 fixtures use `1e-6` tolerance. It does **not** mean every rule × boundary × update × dimension combination is proven equivalent.
- `sequential`/`random` are compared only within the same mode. Python mutates a padded array; TS re-resolves boundaries against a work array. Cross-engine results can differ at boundaries.
- `continuous` boundary handling differs: Python pads exact background values, TS skips out-of-bounds neighbours. `dead` + `continuous` parity is not guaranteed.
- 3D centering and pattern placement are partial and asymmetric between engines.
- The recorded green `verify.sh` result is historical evidence. This audit did not re-run the full suite because no application source changed; claiming a fresh run would be false.
- Version labels are inconsistent: Python 1.0.0, changelog v0.1.0, semantics v1.0, web 0.0.0 private.

## 2. Corrected ecosystem landscape

The following entries supersede the corresponding claims in the original dossier. Licenses are from repository evidence checked on 2026-12-03; they can change and require rechecking before reuse.

| Project | Canonical source | License / status | What it actually is | Correction |
|---|---|---|---|---|
| CellPyLib | `https://github.com/lantunes/cellpylib` | Apache-2.0 (`LICENSE.txt`) | Pure-NumPy 1D/2D CA library; rule classes in `ca_functions.py`; periodic-only; dormant | Source paths corrected; no `rules.py`/`nks_rule.py`/`evolving_ca.py` |
| CAX | `https://github.com/maxencefaldor/cax` | MIT | JAX/Flax complex-systems framework; `core/cs.py`, `core/perceive/`, `core/update/`, `cs/` | No `src/cax/systems`; paths corrected |
| DynamicGrids.jl | `https://github.com/cesaraustralia/DynamicGrids.jl` | MIT raw `LICENSE.md`; GitHub API `NOASSERTION` | Julia grid simulation framework; rules, wrappers, outputs, GPU direction | Stale `src/core.jl`, `src/grids.jl`, etc. corrected |
| Golly | `https://sourceforge.net/projects/golly/` | GPL-2.0-or-later | Mature Life-like engine, HashLife, RuleLoader, 3D `bgolly` | `GollyGang/golly` is 404; SourceForge canonical |
| Golly Ready | `https://github.com/GollyGang/ready` | GPL-3.0-only | OpenCL/VTK reaction-diffusion and mesh CA research tool | Not a general UCA engine |
| FLAME GPU 2 | `https://github.com/FLAMEGPU/FLAMEGPU2` | AGPL-3.0-only + commercial option | Agent-based GPU simulation framework | Not a dense CA core; copyleft |
| Lenia | `https://github.com/Chakazul/Lenia` | MIT | Continuous CA research implementation | Simplified UCA `continuous` is not full Lenia |
| FlowLenia | `https://github.com/erwanplantec/FlowLenia` | **NO_LICENSE_FOUND** | Mass-conserving Lenia research code, JAX | `maxencefaldor/FlowLenia` is 404; MIT claim false; do not copy |
| js-revca | `https://github.com/dmishin/js-revca` | MIT | Reversible Margolus CA with rule/pattern tools | Research reference only |
| TesseraGrid | `https://github.com/James-HoneyBadger/TesseraGrid` | MIT | Python CA engine with benchmark documentation | Active; benchmark not reproduced |
| casim | `https://github.com/JuniMay/casim` | MIT root; `third_party/` unreviewed | C++/Qt/OpenGL/Lua 3D CA simulator | Not a minimal Rust engine |
| CellularAutomata.jl | `https://github.com/natj/CellularAutomata.jl` | MIT | Julia CA toolkit | Distinct from `MartinuzziFrancesco/CellularAutomata.jl` |
| Vivarium | `https://github.com/WonderYard/vivarium` | MIT | WebGPU TypeScript CA toolkit | WebGPU reference; no CPU fallback |
| gpu-io | `https://github.com/amandaghassaei/gpu-io` | MIT | WebGL GPGPU library | Supporting library, not a CA engine |
| GOLDE | `https://github.com/RyanJK5/GOLDE` | MIT | C++ HashLife Game of Life | Life-only technical reference |
| Sandspiel | `https://github.com/MaxBittker/sandspiel` | MIT | Rust/WASM + WebGL falling-sand art | Not a general CA engine |
| GPU.js | `https://github.com/gpujs/gpu.js` | MIT | JS→GPU transpiler | Supporting library; no deterministic CA contract |
| GPU-Cellular-Automata | `https://github.com/dcagigas/GPU-Cellular-Automata` | GPL-3.0 | CUDA implementations of GoL, Forest Fire, Cyclic CA, WireWorld | Canonical corrected; `bryanoliveira`/`kyriakosskordilis` URLs are 404 |
| bryanoliveira/cellular-automata | `https://github.com/bryanoliveira/cellular-automata` | MIT | C++/CUDA/OpenGL dense Life | Separate from GPU-Cellular-Automata |
| NetLogo | `https://github.com/NetLogo/NetLogo` | GPL-2.0 | Agent-based modeling platform | Not a dense CA engine |
| HexLife | **not found** | **NOT_FOUND** | No current canonical repository | Both candidate URLs are 404; do not cite |

## 3. Strongest direct competitors

“Strongest” here means closest to UCA's problem, not highest score. The original numeric ranking is not validated (see `PROJECT_COMPARISON.md` scoring correction).

1. **DynamicGrids.jl** — closest architectural analogue for rules, wrappers, boundaries, outputs, and GPU direction. Julia-only; not a drop-in Python/TS engine; no UCA PRNG contract.
2. **CAX** — closest JAX/accelerated complex-systems framework, including Lenia, FlowLenia, Life, elementary CA, and NCA. It is a research framework, not a UCA-compatible deterministic engine; NCA is a separate subcategory.
3. **Golly** — closest mature Life-like engine with HashLife, unbounded sparse worlds, RuleLoader, and pattern formats. GPL; not a UCA-contract engine; no cross-language parity.
4. **CellPyLib** — closest pure-Python API/test-shape reference for 1D/2D CA, reversible/asynchronous rules, and entropy. Periodic-only; dormant; no PRNG contract.
5. **TesseraGrid** — closest modern Python CA engine with an explicit benchmark methodology. Smaller feature set; benchmark not reproduced.
6. **CellularAutomata.jl** — lightweight Julia toolkit for discrete and continuous CA. Julia-only; not a normative contract.
7. **Vivarium** — closest browser WebGPU CA toolkit with data-driven rules. Small project; no CPU fallback; WebGPU-only.
8. **GOLDE** — strong HashLife/quadtree technical reference, Life-only.
9. **GollyGang/ready** — strong scientific/OpenCL/3D reference, GPL, not a general engine.
10. **FLAME GPU 2** — strong CUDA/agent architecture, AGPL, not a dense CA core.
11. **sandspiel** — browser WASM/WebGL packaging reference, not an engine.
12. **js-revca** — reversible Margolus reference, dormant, not a general engine.

## 4. Strongest technical references

| Reference | Technique worth studying | Limit |
|---|---|---|
| Golly | HashLife, sparse unbounded worlds, RuleLoader, pattern I/O | GPL; mature C++; no UCA PRNG |
| GOLDE | Quadtree/HashLife caches, 8×8 base case, worker | Life-only |
| Ready | OpenCL reaction-diffusion, runtime rules, 3D/mesh | GPL; old release; CI builds but tests unverified |
| CAX | `ComplexSystem` perceive/update split, JAX/XLA, NCA | No UCA int32 contract; float32 XLA not bitwise |
| DynamicGrids.jl | Rule/wrapper composition, outputs, sparse/GPU direction | Julia; different semantics |
| CellPyLib | Functional `evolve`, rule classes, entropy/mutual information | Periodic-only; dormant |
| js-revca | Margolus block partitioning, invertibility checks | Reversible-only |
| Vivarium / gpu-io | WebGPU/WebGL compute and ping-pong buffers | Rendering/compute references, no parity |
| GPU-Cellular-Automata | Look-Up Table, AN5D temporal blocking, packet coding, 4-bit WireWorld | GPL; CUDA; no UCA contract |
| FLAME GPU 2 | Agent messaging, CUDA execution model, CI | AGPL; not dense CA |
| Sandspiel | Rust→WASM browser packaging, WebGL rendering | Art project, not an engine |

## 5. Verified technical approaches

| Approach | Classification | Evidence and applicability |
|---|---|---|
| Dense typed arrays + vectorized synchronous update | `PROVEN-LOCAL` | UCA implementation and fixtures; fast for dense grids |
| Three-way fixture agreement with a naive reference | `PROVEN-LOCAL` | `reference_impl.py` + generated fixtures; strongest correctness gate |
| Exact Mulberry32 cross-language PRNG | `PROVEN-LOCAL` | Identical implementations and RNG fixtures |
| Staged output for synchronous, work array for sequential/random | `PROVEN-LOCAL` | Required by update semantics |
| Snapshot history + `step_back` | `PROVEN-LOCAL` | Implemented; grid/generation only, no PRNG rewind |
| Canvas2D `putImageData` rendering | `PROVEN-LOCAL` | Implemented; not benchmarked |
| Web Worker offload with transferables | `EXPERIMENTAL` | Referenced by external projects; not implemented or measured in UCA |
| WebGPU compute | `EXPERIMENTAL` | External references only; no UCA parity or benchmark |
| Sparse/unbounded grids | `EXPERIMENTAL` | Not implemented; would require separate semantics |
| HashLife | `EXPERIMENTAL` | External references; Life-specific, not a general UCA mode |
| NCA/differentiable CA | `EXPERIMENTAL` | CAX/NCAtorch references; separate research subcategory |
| Arbitrary-code plugins | `UNNECESSARY` / unsafe | No need; conflicts with determinism and security |
| GPU for sequential/random | `UNNECESSARY` | Reordering would break semantics |
| Full checkpointing now | `UNNECESSARY` for current scope | Snapshot + step_back exists; full checkpoint is a future format decision |
| Replacing dense with sparse by default | `UNNECESSARY` | No evidence of a dense-grid problem; would change semantics |

## 6. Licensing considerations

- **UCA itself:** no license file, no package license field. Status is **Unknown / no license found**. Public visibility is not a grant. No license was added or selected.
- **FlowLenia:** no license found; research reading only. Do not copy source.
- **GPU-Cellular-Automata:** GPL-3.0; copyleft review required before any reuse.
- **Golly:** GPL-2.0-or-later; **Ready:** GPL-3.0-only; **FLAME GPU 2:** AGPL-3.0-only plus a commercial option; **NetLogo:** GPL-2.0. These are not compatible with an undecided or permissive distribution without review.
- **casim:** MIT root license does not automatically cover bundled `third_party/` code.
- **HexLife:** canonical repository not found; no license evidence.
- **No-license projects:** public repositories without a license do not permit copying. Techniques may be reimplemented independently from public descriptions, but that is a legal and engineering judgment, not a license grant.
- **Neutral options for the maintainer:** MIT (simple, permissive), Apache-2.0 (permissive plus patent terms), BSD-3-Clause (permissive, attribution), MPL-2.0 (file-level copyleft), GPL-3.0 (strong copyleft). This is technical due diligence, not legal advice.

## 7. Architecture recommendations

These are engineering recommendations, not accepted project decisions. Dispositions are in `ADR_DECISION_REGISTER.md`.

1. **Keep the contract first.** `docs/SEMANTICS.md` remains normative; model JSON remains data; no arbitrary code in models.
2. **Keep synchronous CPU as the reference.** Any worker/GPU backend must match it or fall back; no silent semantic switch.
3. **Preserve three-way fixtures.** Extend coverage for sequential/random, continuous boundaries, and 3D before claiming parity.
4. **Make PRNG state explicit.** Exact Mulberry32 stays; add state export/restore as a checkpoint capability, not as silent undo.
5. **Keep dense bounded grids as the default.** Sparse/unbounded/HashLife belong in separate, versioned modes.
6. **Do not conflate buffers.** Staged output is for synchronous; work-array immediate writes are for sequential/random; history and rendering are separate.
7. **Keep history honest.** Default 64 snapshots, configurable; `step_back` restores grid/generation only; full checkpoint and replay are separate formats.
8. **Keep rendering separate.** Canvas2D is the baseline; optimize only after measurement.
9. **Defer worker and WebGPU.** No measured UCA problem justifies the complexity yet; revisit with profiling and parity tests.
10. **Keep 3D semantics separate from slice rendering.** Specify centering/pattern behavior before claiming 3D parity.
11. **Do not add unsandboxed plugins.** The restricted expression language is the extension boundary.
12. **Do not optimize without evidence.** Profile, compare outputs, measure memory, and label external claims as external.

## 8. Remaining uncertainties

| Uncertainty | Why it remains | What would resolve it |
|---|---|---|
| Exact cross-engine parity for all rule × boundary × update × dimension combinations | Current fixtures cover synchronous broadly and sequential/random narrowly | A generated parity matrix with per-combination fixtures |
| Continuous boundary parity | Python pads; TS skips OOB | A pinned continuous-boundary contract and tests |
| 3D centering and pattern behavior | Engines differ; patterns are not fully 3D | A 3D placement specification and fixtures |
| PRNG state restoration | Not implemented | A checkpoint format including RNG state |
| Full checkpoint/replay format | Only snapshots exist | ADR-014 design and round-trip tests |
| Worker benefit | Not implemented or measured | Main-thread profiling on target grids |
| WebGPU benefit and parity | Not implemented; external claims only | Per-rule GPU prototypes with CPU equality tests |
| Sparse/HashLife benefit | Not implemented | A separate mode with its own contract and benchmarks |
| UCA license | Maintainer decision | Explicit owner decision and legal review |
| External project maintenance | Mutable metadata | Dated rechecks before adoption |
| Original scores | Arithmetic conflicts | A revised scoring methodology and tie policy |

## 9. Consolidated verdict

The dossier is now internally consistent on the facts that matter for engineering decisions: canonical repositories, licenses, UCA model fields, PRNG behavior, expression semantics, history limits, and parity scope. The main unresolved items are deliberate deferrals, not contradictions: UCA licensing, worker/WebGPU adoption, sparse/HashLife, and full checkpoint/replay.

The verified baseline supports continued work on the existing synchronous dense engine and its fixture gate. It does **not** support claims of full cross-mode parity, full 3D support, worker offload, GPU acceleration, full checkpointing, or a chosen license.

### Parity update (2026-12-03)

A three-way parity harness (`shared/parity/`, `scripts/parity_check.py`) now exercises 115 configurations across Python, TypeScript, and the naive reference: 106 `EXACT`, 9 `TOLERANCE` (Lenia float32), 0 divergent, 0 errors. Immediate-visibility modes are compared only within the same mode, as required.

The statement above still holds for the untested configurations, but the tested subset now supports a narrower claim: parity is verified with limitations. Closed during this pass: Python's stale padded halo under `sequential`/`random`, per-generation PRNG draw order for `stochastic_fire`/`epidemic`/`vegetation`, and Python's 0-d expression result for constant expressions. Still open: an independent oracle for `expression`, thin 3D coverage, float32 coverage limited to Lenia, history/undo/PRNG-state and serialization parity. No worker, GPU, sparse-grid, or licensing decision was made.
