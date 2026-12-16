# ADR decision register — UCA Engine

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Review date:** 2026-12-03  
**Scope:** disposition review of the 17 proposals in `ADR_PROPOSALS.md`.  
**Critical status rule:** **No ADR in this register is accepted as a project decision.** A disposition of “recommend accept” is an engineering recommendation to the maintainer, not an approval. Every ADR remains `proposed` until the maintainer explicitly accepts it. No ADR was implemented and no application source was changed.

## Disposition vocabulary

| Disposition | Meaning |
|---|---|
| `RECOMMEND ACCEPT` | The proposal is technically sound on current evidence and should be adopted by the maintainer as the project direction. Still not an approved decision. |
| `DEFER` | The proposal is reasonable but its cost or risk is not justified until a stated trigger or milestone. |
| `DEFERRED — MAINTAINER DECISION REQUIRED` | The decision belongs to the project owner and cannot be made by this review (licensing). |
| `REJECT` | Not recommended. None of the 17 proposals received an outright reject. |

## Summary

| ADR | Title | Disposition | Primary reason |
|---|---|---|---|
| ADR-001 | Contract-first, model-as-data | **RECOMMEND ACCEPT** | Already the architecture; preserves the only cross-engine correctness gate. |
| ADR-002 | Synchronous CPU semantics are normative | **RECOMMEND ACCEPT** | Matches the contract, fixtures, and current implementation. |
| ADR-003 | Python/TS/naive-reference lockstep | **RECOMMEND ACCEPT** | Three-way fixtures are the strongest existing evidence; extend coverage. |
| ADR-004 | Exact Mulberry32 and explicit PRNG state | **RECOMMEND ACCEPT** | Determinism requires exact draws; explicit state is the missing piece. |
| ADR-005 | Sequential/random are distinct semantics | **RECOMMEND ACCEPT** | Prevents false parity claims and unsafe GPU reordering. |
| ADR-006 | Synchronous CPU reference with runtime-safe fallback | **RECOMMEND ACCEPT** | Backends must not silently change results. |
| ADR-007 | Optional one-module worker + transferables | **DEFER** | No measured UI-blocking problem; worker directory is empty. |
| ADR-008 | Dense bounded default; sparse/unbounded separate | **RECOMMEND ACCEPT** | Sparse would change semantics and memory model. |
| ADR-009 | Staged output vs work-array immediate writes | **RECOMMEND ACCEPT** | Correctly separates double buffering from history and rendering. |
| ADR-010 | Snapshot history + step_back; no silent PRNG rewind | **RECOMMEND ACCEPT** | Matches current behavior and avoids false replay guarantees. |
| ADR-011 | Simulation separate from rendering; Canvas2D baseline | **RECOMMEND ACCEPT** | Current architecture is already decoupled and testable. |
| ADR-012 | Optional WebGPU/WebGL for eligible synchronous rules | **DEFER** | No measured benefit, no parity harness, browser/device risk. |
| ADR-013 | 3D engine semantics separate from 2D slice rendering | **RECOMMEND ACCEPT** | Current slice rendering is explicitly partial. |
| ADR-014 | Versioned, distinct serialization formats | **RECOMMEND ACCEPT** | Current `to_dict` is not a full checkpoint. |
| ADR-015 | No unsandboxed arbitrary-code plugins | **RECOMMEND ACCEPT** | Expression language is the safe extension boundary. |
| ADR-016 | UCA license decision deferred | **DEFERRED — MAINTAINER DECISION REQUIRED** | No license exists; research must not choose one. |
| ADR-017 | Optimize only after profiling and output equality | **RECOMMEND ACCEPT** | Prevents unverified speed claims and semantic drift. |

---

## ADR-001 — Contract-first, model-as-data

| Field | Content |
|---|---|
| **Decision title** | Keep the normative semantics contract and JSON model as data, not arbitrary code. |
| **Problem** | Two engines and a reference implementation can drift; executable model code would make parity and security unverifiable. |
| **Current UCA architecture and constraints** | `docs/SEMANTICS.md` v1.0 is normative; models are JSON validated by `spec.py`/`spec.ts`; no model code execution; 13 rule types. |
| **Available alternatives** | (a) Contract-first data models; (b) per-engine model code; (c) embedded scripts/plugins; (d) a single shared runtime. |
| **Technical trade-offs** | Data models constrain expressiveness but enable fixtures, validation, and cross-language agreement. Embedded code would add power and unverifiable risk. |
| **Evidence** | `docs/SEMANTICS.md`; `shared/schemas/`; `python/uca_engine/core/spec.py`; `web/src/simulation/spec.ts`; green `scripts/verify.sh` on 2026-12-01. |
| **Determinism and parity** | Strong: the contract and fixtures define behavior; no hidden code path. |
| **Performance** | Neutral; data dispatch has small overhead but no evidence it is the bottleneck. |
| **Compatibility** | Preserves current Python/TS APIs and model files. |
| **Testing and validation** | Existing fixture and validation suites; add schema-version tests. |
| **Risks** | Contract changes require lockstep edits; a schema change without a version bump can silently break consumers. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | This is already the project's core design and the basis of its correctness evidence. Replacing it would be a rewrite with no demonstrated benefit. |

## ADR-002 — Synchronous CPU semantics are normative

| Field | Content |
|---|---|
| **Decision title** | Keep synchronous CPU execution as the normative semantics and reference path. |
| **Problem** | Backends can differ in update visibility, draw order, and floating-point behavior. |
| **Current UCA architecture and constraints** | `synchronous`, `sequential`, and `random` modes; synchronous uses previous-grid reads; int32 exact and float32 at `1e-6`; no GPU/worker execution. |
| **Available alternatives** | (a) Synchronous CPU normative; (b) treat GPU/worker as normative; (c) allow per-backend semantics. |
| **Technical trade-offs** | CPU is slower but verifiable. GPU is faster in principle but changes ordering and precision. |
| **Evidence** | `docs/SEMANTICS.md`; `python/uca_engine/core/simulation.py`; `web/src/simulation/simulation.ts`; fixtures. |
| **Determinism and parity** | Strongest available; int32 byte-exact, float32 tolerance. |
| **Performance** | Single-threaded dense; recorded project-local numbers only; no new measurement. |
| **Compatibility** | Preserves all current models and APIs. |
| **Testing and validation** | Fixture conformance and cross-engine tests; any backend must match. |
| **Risks** | Large grids may be slow; that is a performance problem, not a reason to change semantics. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | A normative path is necessary to define correctness; CPU synchronous is the only path with broad fixture evidence. |

## ADR-003 — Python/TS/naive-reference lockstep

| Field | Content |
|---|---|
| **Decision title** | Maintain three-way lockstep agreement through generated fixtures and a naive reference. |
| **Problem** | Two implementations can agree with each other while both diverge from the documented contract. |
| **Current UCA architecture and constraints** | `scripts/reference_impl.py` has no `uca_engine` imports; `gen_fixtures.py` generates shared fixtures; `verify.sh` requires byte-identical regeneration. |
| **Available alternatives** | (a) Three-way fixtures; (b) Python-only tests; (c) TS-only tests; (d) translation/merging of test suites. |
| **Technical trade-offs** | Three-way fixtures are expensive to extend but detect shared mistakes; translation would hide divergence. |
| **Evidence** | `scripts/reference_impl.py`; `scripts/gen_fixtures.py`; `shared/fixtures/`; `scripts/verify.sh`; 201 Python + 93 web tests on 2026-12-01. |
| **Determinism and parity** | Directly enforces synchronous int32 exactness and float32 tolerance. |
| **Performance** | Fixture generation is slower than unit tests; acceptable for a correctness gate. |
| **Compatibility** | No runtime API change. |
| **Testing and validation** | Regenerate fixtures after any semantic change; fail on byte differences. |
| **Risks** | Fixtures can be regenerated to mask a bug if the reference is changed carelessly; the reference must be reviewed independently. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | This is the project's strongest correctness mechanism. The audit found no reason to weaken it. |

## ADR-004 — Exact Mulberry32 and explicit PRNG state

| Field | Content |
|---|---|
| **Decision title** | Keep exact Mulberry32 draws and expose/restore PRNG state explicitly rather than silently reseeding. |
| **Problem** | Stochastic rules, random initialization, and random update order depend on draw order; replay and undo are impossible without PRNG state. |
| **Current UCA architecture and constraints** | Mulberry32 is implemented identically in Python/TS; seed default 0; draw order is contractual. `reset`, `clear`, `randomize`, and `step_back` do not restore PRNG state; `randomize` consumes draws. No PRNG state serialization exists. |
| **Available alternatives** | (a) Exact Mulberry32 + explicit state; (b) platform RNG; (c) reseed on reset/undo; (d) ignore replay. |
| **Technical trade-offs** | Explicit state adds API/format surface but makes replay honest. Reseeding would silently change results. |
| **Evidence** | `python/uca_engine/core/rng.py`; `web/src/simulation/rng.ts`; `shared/fixtures/rng_consumption.json`; `docs/SEMANTICS.md`; source inspection of simulation reset/clear/randomize/step_back. |
| **Determinism and parity** | Required for cross-language stochastic agreement; current draws are exact but state is not exposed. |
| **Performance** | Negligible for state capture relative to stepping. |
| **Compatibility** | Adding state export is additive; changing reset semantics would be breaking and is not proposed. |
| **Testing and validation** | Draw-consumption fixtures; state round-trip tests; replay equality tests. |
| **Risks** | Exposing state can invite unsupported “rewind” expectations; document that state restore is a checkpoint feature, not undo. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | Determinism claims are only credible if the PRNG state is explicit. The current implementation already has the exact algorithm; the missing piece is state handling. |

## ADR-005 — Sequential/random are distinct semantics

| Field | Content |
|---|---|
| **Decision title** | Treat `sequential` and `random` as distinct update semantics, not as interchangeable parallel versions of `synchronous`. |
| **Problem** | Immediate visibility and random order produce different results; comparing them to synchronous or to each other creates false parity claims. |
| **Current UCA architecture and constraints** | Three update modes; sequential is row-major; random uses a Mulberry32 Fisher–Yates permutation; both use immediate visibility; cross-engine parity is only same-mode and incompletely tested. |
| **Available alternatives** | (a) Keep distinct semantics; (b) force all modes to synchronous results; (c) allow GPU reordering. |
| **Technical trade-offs** | Distinct semantics are scientifically meaningful but harder to test and optimize. Forcing equivalence would erase the modes' purpose. |
| **Evidence** | `docs/SEMANTICS.md`; `python/uca_engine/rules/` dual `step_sync`/`cell_value`; `web/src/simulation/rules.ts`; known Python padded-array vs TS work-array caveats. |
| **Determinism and parity** | Same-mode determinism is intended; cross-mode equality is not a requirement. |
| **Performance** | Sequential/random are much slower; that is inherent to immediate visibility. |
| **Compatibility** | Preserves current model semantics. |
| **Testing and validation** | Same-mode fixtures per engine; explicit non-equality tests; document boundary caveats. |
| **Risks** | Users may assume all modes agree; UI/docs must state otherwise. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | The distinction is already normative and scientifically necessary; pretending otherwise would create incorrect tests. |

## ADR-006 — Synchronous CPU reference with runtime-safe fallback

| Field | Content |
|---|---|
| **Decision title** | Any worker or accelerated backend must fall back to the synchronous CPU path rather than silently changing semantics. |
| **Problem** | A backend that is unavailable or produces different results can break reproducibility. |
| **Current UCA architecture and constraints** | No worker/GPU backend exists; `web/src/workers/` is empty; simulation runs on the main thread. |
| **Available alternatives** | (a) CPU reference + explicit fallback; (b) backend-specific semantics; (c) hard failure without fallback. |
| **Technical trade-offs** | Fallback adds branching and test surface but protects correctness. Backend-specific semantics would fragment the contract. |
| **Evidence** | `web/src/simulation/`; `web/src/workers/`; `docs/SEMANTICS.md`; ADR-002. |
| **Determinism and parity** | Fallback must produce the same output as the reference; no silent precision change. |
| **Performance** | Fallback may be slower; correctness takes precedence. |
| **Compatibility** | Additive if the public simulation API is unchanged. |
| **Testing and validation** | Run the same fixtures with backend on/off; compare outputs. |
| **Risks** | Fallback paths can rot if untested; require CI coverage. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | A fallback is the minimum safety condition for any future acceleration. |

## ADR-007 — Optional one-module worker + transferables

| Field | Content |
|---|---|
| **Decision title** | If a worker is added, use one module worker per simulation with transferables and buffer recycling; no SharedArrayBuffer by default. |
| **Problem** | Main-thread stepping can block rendering on large grids. |
| **Current UCA architecture and constraints** | No worker implementation; `web/src/workers/` exists but is empty; simulation state is main-thread; no measured UI-blocking profile in this audit. |
| **Available alternatives** | (a) One worker per simulation; (b) worker pool; (c) SharedArrayBuffer + Atomics; (d) remain main-thread. |
| **Technical trade-offs** | One worker isolates work but adds message/transfer overhead and state-ownership complexity. A pool is overkill for one grid. SAB adds cross-origin-isolation constraints. |
| **Evidence** | `web/src/workers/` empty; `web/src/simulation/`; ADR-006; no benchmark evidence of main-thread jank in the dossier. |
| **Determinism and parity** | Worker must run the same synchronous algorithm and fixtures; transfer must not change values. |
| **Performance** | Unproven for UCA; transfer/structured-clone costs may dominate small grids. |
| **Compatibility** | Browser support for module workers is broad but not universal; fallback required. |
| **Testing and validation** | Output equality with worker on/off; cancellation/reset/resize tests; leak checks for recycled buffers. |
| **Risks** | State duplication, stale grids, transfer detachment bugs, and debugging complexity. |
| **Disposition** | **DEFER** (proposal only). |
| **Reasons** | The problem is plausible but unmeasured. Revisit when profiling shows a main-thread long task or visible jank on a representative grid, and when a fallback/parity harness exists. |

## ADR-008 — Dense bounded default; sparse/unbounded separate

| Field | Content |
|---|---|
| **Decision title** | Keep dense bounded grids as the default; implement sparse, unbounded, or HashLife as separate versioned modes. |
| **Problem** | Sparse and unbounded semantics differ from dense bounded semantics and can silently change results and memory behavior. |
| **Current UCA architecture and constraints** | Dense NumPy/typed arrays; max `2^24` cells; 1D/2D/3D; four boundaries; no sparse, chunking, or HashLife. |
| **Available alternatives** | (a) Dense default + separate sparse mode; (b) replace dense with sparse; (c) hybrid automatic switching. |
| **Technical trade-offs** | Separate modes preserve the contract but duplicate rule logic. Automatic switching creates hidden semantic changes. |
| **Evidence** | `python/uca_engine/core/grid.py`; `web/src/simulation/grid.ts`; `docs/SEMANTICS.md`; `UCA_ENGINE_BASELINE.md`. |
| **Determinism and parity** | Dense path remains normative; sparse must define its own draw order and boundary behavior. |
| **Performance** | Sparse can be much faster for sparse populations but slower for dense ones; no UCA measurement. |
| **Compatibility** | Additive if selected explicitly by model or API. |
| **Testing and validation** | Separate fixtures and invariants; no cross-mode equality claim. |
| **Risks** | Two engines × two representations multiplies maintenance; sparse semantics can leak into the default path. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | The default must stay simple and verified. Sparse is a future capability, not a replacement. |

## ADR-009 — Staged output vs work-array immediate writes

| Field | Content |
|---|---|
| **Decision title** | Use staged output for synchronous updates and work-array immediate writes for sequential/random; do not conflate double buffering with history or rendering. |
| **Problem** | Mixing output buffers, history snapshots, and rendering buffers causes stale reads and incorrect semantics. |
| **Current UCA architecture and constraints** | Synchronous reads the previous grid and writes a new grid; sequential/random mutate a work array with immediate visibility; history stores snapshots; rendering reads the current grid. |
| **Available alternatives** | (a) Staged vs immediate by mode; (b) always double-buffer; (c) always in-place. |
| **Technical trade-offs** | Mode-specific buffering is correct but adds code paths. Always double-buffering would break immediate visibility. |
| **Evidence** | `docs/SEMANTICS.md` update-order section; `python/uca_engine/core/simulation.py`; `web/src/simulation/simulation.ts`; ADR-005. |
| **Determinism and parity** | Directly determines update visibility and therefore results. |
| **Performance** | Staged output costs one grid copy; immediate writes avoid it but are inherently sequential. |
| **Compatibility** | Preserves current semantics. |
| **Testing and validation** | Fixtures per update mode; tests that history and rendering do not alias the live grid. |
| **Risks** | Buffer aliasing and accidental in-place mutation of history snapshots. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | The distinction is already required by the contract and is a common source of CA bugs. |

## ADR-010 — Snapshot history + step_back; no silent PRNG rewind

| Field | Content |
|---|---|
| **Decision title** | Keep snapshot history and `step_back` for grid/generation, but do not silently rewind the PRNG; make replay and full checkpointing separate features. |
| **Problem** | Users expect “back” to restore the exact prior state, but the PRNG has advanced. |
| **Current UCA architecture and constraints** | `history_limit` default 64, configurable; snapshots copy before step; `step_back` pops and decrements generation; PRNG is not restored; no redo, branching, or replay format. |
| **Available alternatives** | (a) Snapshot + explicit PRNG caveat; (b) full state snapshots including PRNG; (c) deterministic replay from seed; (d) no history. |
| **Technical trade-offs** | Full state is heavier but honest; replay is compact but requires a complete input log; snapshot-only is cheap but cannot reproduce stochastic futures. |
| **Evidence** | `python/uca_engine/core/simulation.py`; `web/src/simulation/simulation.ts`; `docs/SEMANTICS.md`; ADR-004, ADR-014. |
| **Determinism and parity** | Grid/generation restore is exact; stochastic continuation after `step_back` is not the same timeline. |
| **Performance** | Memory scales with `history_limit × cells × bytes`; default 64 is a trade-off, not a hard limit. |
| **Compatibility** | Current behavior retained; new checkpoint/replay APIs would be additive. |
| **Testing and validation** | Tests for step_back grid equality, PRNG divergence, history-limit behavior, and future checkpoint round-trips. |
| **Risks** | Users may believe undo is exact; UI must label it clearly. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | It matches the implemented behavior and avoids a false reproducibility claim. Full checkpointing remains a separate decision. |

## ADR-011 — Simulation separate from rendering; Canvas2D baseline

| Field | Content |
|---|---|
| **Decision title** | Keep simulation independent of rendering and use Canvas2D full redraw as the baseline. |
| **Problem** | Coupling simulation to a renderer makes headless testing and alternative backends difficult. |
| **Current UCA architecture and constraints** | `web/src/simulation/` is separate from `web/src/rendering/`; Canvas2D `putImageData`; 3D renders a 2D slice; no WebGL/WebGPU. |
| **Available alternatives** | (a) Decoupled simulation + Canvas2D; (b) renderer-owned simulation; (c) GPU-first renderer. |
| **Technical trade-offs** | Canvas2D is simple and portable but may be slow for very large grids; GPU rendering adds complexity and parity risk. |
| **Evidence** | `web/src/rendering/renderer.ts`; `web/src/components/Canvas.tsx`; `web/src/simulation/`; no rendering benchmark in this audit. |
| **Determinism and parity** | Rendering does not affect simulation results; decoupling preserves that. |
| **Performance** | Unmeasured; full redraw is a known baseline, not an optimization claim. |
| **Compatibility** | Works in current browsers; no GPU requirement. |
| **Testing and validation** | Headless simulation tests; visual smoke tests separate from the correctness gate. |
| **Risks** | Large-grid rendering may become the bottleneck; optimize only after measurement (ADR-017). |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | The separation is already present and is a prerequisite for safe rendering experiments. |

## ADR-012 — Optional WebGPU/WebGL for eligible synchronous rules

| Field | Content |
|---|---|
| **Decision title** | Consider WebGPU/WebGL only for eligible synchronous dense rules, with CPU fallback and no use for sequential/random. |
| **Problem** | Browser GPU compute could accelerate large synchronous grids. |
| **Current UCA architecture and constraints** | No WebGPU/WebGL; Canvas2D only; no GPU parity harness; browser/device support varies. |
| **Available alternatives** | (a) Optional GPU for eligible rules; (b) GPU for all rules; (c) remain CPU-only. |
| **Technical trade-offs** | GPU can be faster but introduces precision, ordering, transfer, and compatibility risks. Sequential/random cannot be reordered safely. |
| **Evidence** | `web/src/simulation/`; `web/src/rendering/`; external WebGPU projects (Vivarium, gpu-io) are references, not UCA measurements. |
| **Determinism and parity** | Must match CPU fixtures; float32 fast-math and accumulation order are risks. |
| **Performance** | No measured UCA benefit; external claims are `PROJECT_REPORTED`. |
| **Compatibility** | WebGPU support is not universal; fallback required. |
| **Testing and validation** | Per-rule parity tests, device/browser matrix, fallback tests, and benchmarks before adoption. |
| **Risks** | Silent precision changes, driver bugs, and a second implementation to maintain. |
| **Disposition** | **DEFER** (proposal only). |
| **Reasons** | The cost is high and the benefit is unproven for UCA. Revisit after profiling identifies GPU-eligible bottlenecks and a parity harness exists. |

## ADR-013 — 3D engine semantics separate from 2D slice rendering

| Field | Content |
|---|---|
| **Decision title** | Keep 3D simulation semantics independent of the 2D slice renderer; do not silently change 3D pattern or centering behavior. |
| **Problem** | The studio renders a 2D slice, which can be mistaken for full 3D support; centering and pattern placement differ across engines. |
| **Current UCA architecture and constraints** | 1D/2D/3D dense grids; 3D offsets supported; studio renders `z=0`; Python centered uses a z offset, TS uses x/y; patterns are not fully 3D. |
| **Available alternatives** | (a) Separate engine semantics and slice rendering; (b) full 3D renderer; (c) restrict 3D to headless. |
| **Technical trade-offs** | Separation preserves engine correctness but leaves a limited UI. A full renderer is a large project. |
| **Evidence** | `docs/SEMANTICS.md`; `python/uca_engine/core/simulation.py`; `web/src/simulation/simulation.ts`; `UCA_ENGINE_BASELINE.md` 3D caveats. |
| **Determinism and parity** | 3D centering/pattern behavior must be specified before parity claims. |
| **Performance** | 3D memory scales with depth; no benchmark. |
| **Compatibility** | No change to existing 1D/2D behavior. |
| **Testing and validation** | 3D fixtures for centered/pattern/boundary cases; slice-rendering smoke tests. |
| **Risks** | Users may assume the slice is the full volume; UI must state the limitation. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | The engine already supports 3D data; conflating it with slice rendering would create false capability claims. |

## ADR-014 — Versioned, distinct serialization formats

| Field | Content |
|---|---|
| **Decision title** | Define distinct versioned formats for model, grid snapshot, full checkpoint, and pattern; do not call the current `to_dict` a full checkpoint. |
| **Problem** | Serialization currently mixes model, grid, generation, and stats without a versioned envelope or full state. |
| **Current UCA architecture and constraints** | `to_dict`/`toDict` serialize model/grid/generation/stats; no history, RNG state, seed provenance, or replay log; Python `from_dict` initializes then overwrites; TS applies defaults. |
| **Available alternatives** | (a) Distinct versioned formats; (b) one opaque format; (c) no formal format. |
| **Technical trade-offs** | Separate formats are clearer but require schema/version work; one format is simpler but ambiguous. |
| **Evidence** | `python/uca_engine/core/simulation.py`; `web/src/simulation/simulation.ts`; `shared/schemas/`; ADR-004, ADR-010. |
| **Determinism and parity** | A full checkpoint must include RNG state and history to reproduce stochastic futures. |
| **Performance** | Serialization size grows with grid/history; no measurement. |
| **Compatibility** | Existing snapshot JSON can remain a supported subset. |
| **Testing and validation** | Round-trip tests per format; reject unknown versions; cross-engine load tests. |
| **Risks** | Format proliferation and migration burden. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | The current API is useful but not a checkpoint; naming it accurately prevents data-loss expectations. |

## ADR-015 — No unsandboxed arbitrary-code plugins

| Field | Content |
|---|---|
| **Decision title** | Do not add unsandboxed arbitrary-code plugins; keep the restricted expression language as the extension boundary. |
| **Problem** | Model files or plugins that execute arbitrary code create security, determinism, and portability risks. |
| **Current UCA architecture and constraints** | 13 built-in rule types; restricted expression parser; no `eval`; no plugin registry; no remote code loading. |
| **Available alternatives** | (a) Restricted expression only; (b) sandboxed plugin API; (c) unsandboxed plugins. |
| **Technical trade-offs** | Restricted expressions limit expressiveness but are portable and auditable. Sandboxing is complex; unsandboxed code is unacceptable for shared models. |
| **Evidence** | `python/uca_engine/rules/expression.py`; `web/src/simulation/expression.ts`; `docs/SEMANTICS.md`; `LICENSE_AND_SECURITY_REVIEW.md`. |
| **Determinism and parity** | Expression semantics are shared and testable; arbitrary code would not be. |
| **Performance** | Expression evaluation is slower than native rules but bounded. |
| **Compatibility** | Preserves the model format and both engines. |
| **Testing and validation** | Parser/evaluator tests; adversarial input review; no network or filesystem access. |
| **Risks** | Users may want richer rules; a future capability API must be designed with a sandbox. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | The current boundary is safe and already cross-language. Adding unsandboxed code would undermine the project's main guarantees. |

## ADR-016 — UCA license decision deferred

| Field | Content |
|---|---|
| **Decision title** | Defer UCA's own license choice to the maintainer; do not add a license, change metadata, or reuse external source before a decision. |
| **Problem** | UCA has no license file or package license field; public visibility does not grant reuse rights; external adoption is legally ambiguous. |
| **Current UCA architecture and constraints** | No `LICENSE`/`COPYING`/`NOTICE`; `pyproject.toml` and `package.json` have no license field; no commits; third-party dependencies exist but were not audited for distribution. |
| **Available alternatives** | MIT; Apache-2.0; BSD-3-Clause; MPL-2.0; GPL-3.0; proprietary/no public license. |
| **Technical trade-offs** | Permissive licenses maximize reuse with attribution; Apache-2.0 adds patent terms; MPL-2.0 is file-level copyleft; GPL-3.0 requires copyleft distribution; no license reserves all rights. This is technical due diligence, not legal advice. |
| **Evidence** | Repository root; `python/pyproject.toml`; `web/package.json`; `LICENSE_AND_SECURITY_REVIEW.md`; `CORRECTION_LOG.md` C-001. |
| **Determinism and parity** | No effect. |
| **Performance** | No effect. |
| **Compatibility** | License choice determines whether UCA can be combined with MIT, Apache-2.0, GPL, or AGPL components. |
| **Testing and validation** | Legal review; dependency license inventory; attribution/NOTICE plan. |
| **Risks** | Choosing a license without review can conflict with dependencies or contributor expectations; choosing none blocks legitimate reuse. |
| **Disposition** | **DEFERRED — MAINTAINER DECISION REQUIRED.** |
| **Reasons** | Licensing is an owner decision. This research must not choose or apply one. |

## ADR-017 — Optimize only after profiling and output equality

| Field | Content |
|---|---|
| **Decision title** | Adopt performance changes only after profiling, output-equality checks, and memory measurement; never present an external project's speed as a UCA result. |
| **Problem** | Premature optimization can change semantics; external benchmarks are often unreproduced and not comparable. |
| **Current UCA architecture and constraints** | `scripts/bench.py` uses warmups and timed means; `docs/PERFORMANCE.md` records project-local numbers; no GPU/worker; no CI perf gate. |
| **Available alternatives** | (a) Profile-first with equality gates; (b) optimize by intuition; (c) adopt external techniques without measurement. |
| **Technical trade-offs** | Profiling and equality tests cost time but prevent silent regressions. Intuition-driven optimization risks correctness. |
| **Evidence** | `scripts/bench.py`; `docs/PERFORMANCE.md`; `PERFORMANCE_TECHNIQUES.md`; audit finding that external claims are `PROJECT_REPORTED` or `UNVERIFIED`. |
| **Determinism and parity** | Every optimization must pass the same fixtures before and after. |
| **Performance** | Measurement is the only accepted basis for a speed claim. |
| **Compatibility** | No API change required for profiling. |
| **Testing and validation** | Baseline benchmark, output equality, memory measurement, and regression threshold. |
| **Risks** | Benchmark noise and hardware differences; record environment and methodology. |
| **Disposition** | **RECOMMEND ACCEPT** (proposal only). |
| **Reasons** | The dossier contains unreproduced external claims and score inconsistencies; a measurement discipline is necessary to keep the project honest. |

---

## Cross-ADR consistency

- ADR-002, ADR-005, and ADR-009 agree that update order determines buffering and visibility.
- ADR-004 and ADR-010 agree that PRNG state is not silently rewound; ADR-014 makes checkpointing explicit.
- ADR-006 constrains ADR-007 and ADR-012: any backend must fall back to the synchronous CPU reference.
- ADR-008 and ADR-013 keep alternative representations and dimensions separate from the normative dense 2D/3D engine.
- ADR-016 is independent of all technical decisions and blocks external source reuse, not internal design.
- No disposition authorizes implementation. A maintainer approval is still required for every accepted recommendation.
