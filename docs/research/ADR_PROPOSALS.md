# Proposed architecture decision records — UCA Engine

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

> **Historical proposal record (2026-12-01), preserved for traceability.** All ADRs here remain `proposed`, not accepted. Post-audit dispositions and rationale for every proposal are in `ADR_DECISION_REGISTER.md`; that register supersedes this document only for disposition, not for the original proposal text.

**Date:** 2026-12-01  
**Status of every ADR below:** `proposed`, **not accepted**, **not implemented**  
**Deciders:** UCA maintainers; explicit human approval required for any real change, especially semantics, PRNG, schema, plugins, licensing, worker, backend, or source reuse.  
**Context source:** independent audit `RESEARCH_QUALITY_AUDIT.md`; evidence `EVIDENCE_REGISTER.md`; classification `TECHNIQUE_CLASSIFICATION.md`; normative `docs/SEMANTICS.md v1.0`; current local source.  
**Scope:** recommendations only. No app source changed; no `docs/adr/` created; no tests/fixtures modified; no packages installed; no external source copied; no license selected/changed.

This uses Nygard-style ADR sections adapted for proposed research. Each ADR states **context, proposed decision, alternatives, consequences, risks/mitigation, validation, and evidence**. `Not verified` remains explicit. No precise implementation time or performance estimate is made.

---

## ADR index

| ADR | Title | Status | Main linkage |
|---|---|---|---|
| ADR-001 | Contract-first model-as-data, not arbitrary model code | proposed | `T-UCA-MODEL`, `P1-07` |
| ADR-002 | Preserve normative synchronous CPU semantics | proposed | `T-UCA-SYNC`, `T-UCA-BOUNDARY`, `T-UCA-STATE` |
| ADR-003 | Keep Python, TypeScript, and naive reference in lockstep with byte-identical fixtures | proposed | `P1-07`,`P1-08`,`P1-09`, `ADR-001`,`ADR-002` |
| ADR-004 | Preserve exact Mulberry32 and explicit PRNG-state semantics | proposed | `P0-04`, `ADR-009`,`ADR-010`,`ADR-014` |
| ADR-005 | Treat sequential and random as distinct update semantics; prove parity before claims | proposed | `P1-09`, `ADR-004`,`ADR-009` |
| ADR-006 | Require a synchronous CPU fallback for worker and accelerated backends | proposed | `ADR-003`,`ADR-007`,`ADR-012` |
| ADR-007 | Optional one-module-worker + transferables architecture; no SAB by default | proposed | `ADR-006`,`ADR-009`,`ADR-010` |
| ADR-008 | Keep dense bounded grid default; isolate sparse/unbounded/HashLife modes | proposed | `ADR-004`,`ADR-017` |
| ADR-009 | Use staged output for synchronous and precise work semantics for immediate updates | proposed | `ADR-005`,`ADR-010`,`ADR-017` |
| ADR-010 | Snapshot history + `step_back`; no silent PRNG rewind; separate replay/checkpoint | proposed | `P0-04`,`P1-11`, `ADR-004`,`ADR-014` |
| ADR-011 | Separate simulation from rendering; retain Canvas2D baseline; optional rendering optimization | proposed | `ADR-007`,`ADR-013`,`ADR-017` |
| ADR-012 | Optional WebGPU/WebGL acceleration only for eligible synchronous modes; CPU fallback | proposed | `ADR-002`,`ADR-003`,`ADR-004`,`ADR-006`,`ADR-008` |
| ADR-013 | Keep 3D engine semantics separate from current 2D rendering slice; no silent 3D changes | proposed | `P1-10`, `ADR-002`,`ADR-011`,`ADR-014` |
| ADR-014 | Versioned serialization: model, grid, full checkpoint, and pattern formats are distinct | proposed | `P1-11`, `ADR-001`,`ADR-004`,`ADR-010` |
| ADR-015 | No unsandboxed arbitrary-code plugins; safe expression + explicit capability boundary | proposed | `ADR-001`,`ADR-003`, `P2-18` |
| ADR-016 | UCA license decision deferred; no implicit rights; no external source reuse before review | proposed | `P0-01`, `ADR-003`,`ADR-015` |
| ADR-017 | Safe CPU/rendering optimization only after profiling, output equality, and memory measurement | proposed | `ADR-003`,`ADR-004`,`ADR-009`,`ADR-017` |

---

## ADR-001: Contract-first model-as-data, not arbitrary model code

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers; explicit approval required.

### Context

UCA is model-as-data; `docs/SEMANTICS.md v1.0`, JSON Schema 2020-12, shared model/pattern JSON, 13 known rules, and restricted expression already form a contract. Cross-language correctness is the primary correctness gate. Current source differs from prose in schema/runtime edges (`P1-07`,`P1-05`,`P1-06`). External `CAX`, `DynamicGrids`, `Golly RuleLoader`, `CAX NCA`, `casim` Lua, `CellPyLib` custom Python, etc. use arbitrary callbacks/code or other semantics; those are not UCA contract.

### Decision

Preserve **contract-first model-as-data**. Keep current `docs/SEMANTICS.md` normative; strict intended validation and structured `{code,message,path}`; no model-supplied shell/JS/Python/Lua; no dynamic rule loading in model. Add explicit `schema_version`/`semantics_version` only in a separate authorized change; no silent migration. Resolve source/prose mismatches via tests and documentation before extending; no new semantic feature in this task.

### Alternatives considered

- **Copy CAX/DynamicGrids custom-rule API:** pros flexible; cons no UCA cross-language fixture guarantee, no sandbox, no schema stability; not chosen.
- **Arbitrary external plugins:** pros flexibility; cons security/versioning; defer `ADR-015`.
- **Rule-as-data only, no expression:** pros simplest; cons loses current safe expression; not chosen.
- **Silent runtime clamp/fallback:** pros ease; cons hides invalid model; no.
- **Drop schema/runtime distinction:** pros claim simplicity; cons inaccurate; no.

### Consequences

**Positive:** reproducibility, strict cross-language parity, safe untrusted-model story, easy portability, testability. **Negative:** less flexible than callback plugins; existing schema/runtime mismatches remain P1 until fixed; versioning work. **Risks:** prose says stricter than source; unknown key behavior; `dtype`/background/nuances; `P1-07`. Mitigation: evidence register, parity tests, no reuse of `P1-07` claims. No implementation. **Validation:** `scripts/verify.sh`; schema + runtime tests; strict unknown fields; JSON nonfinite; no eval; model version; no PRNG change. **Evidence:** `UCA-CONTRACT`,`UCA-SCHEMA`,`UCA-EXPRESSION`, `T-UCA-MODEL`; `ADR-015`.

---

## ADR-002: Preserve normative synchronous CPU semantics

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

Current strongest guarantee is synchronous read-previous/write-next. Exact 1D/2D/3D `[w]/[h,w]/[d,h,w]`; 4 boundaries; sorted offsets; `periodic`,`dead`,`reflective`,`clamp`; `background`; `int32/float32`; `MAX_CELLS`,`MAX_STATES`,`MAX_OFFSETS`; 13 rules; `continuous` synchronous; no GPU. Known `continuous` boundary difference `P1-08`, `sequential/random` `P1-09`. No silent output change allowed.

### Decision

Keep **`synchronous` as default/normative reference**, single CPU, dense, no async. Preserve exact mapping, offset ordering, output staging, state representation, update semantics, numeric tolerances, no silent clamping, no silent PRNG change. Any new `synchronous` fast path must be output-equivalent; no full replacement of `docs/SEMANTICS` in this task. Keep `dead` `background` top-level; no `boundary.background`. Use `dtype`, not `cell_type/cellType`. Do not infer `empty` uses nonzero background from current source. Do not silently accept new update modes; `asynchronous_random_subset` remains rejected.

### Alternatives considered

- **Make GPU/sparse/sequential default:** pros speed; cons semantics; no.
- **Replace `synchronous` semantics with external CA:** pros reuse; cons no parity; no.
- **Silent float32 reduction/clamp changes:** pros speed; cons output; no.
- **Add `asynchronous_random_subset` quietly:** pros flexibility; cons PRNG/order; no.
- **Claim no app bug from research conflict:** prose/source issue still needs test; no claim.

### Consequences

**Positive:** simple reference, reproducible output, safe optimization. **Negative:** known edge gaps not fixed; no acceleration default. **Risks:** `P1-08`,`P1-09`,`P1-10`,`P1-05`. **Validation:** `scripts/verify.sh`; Python+TS+naive reference; shared generated byte-identical; int32 exact; float32 `1e-6`; no order changes; boundary tests; 3D; no performance without output. **Evidence:** `UCA-SYNC`,`UCA-BOUNDARY`,`UCA-PRECISION`,`UCA-STATE`, `T-UCA-SYNC`. No implementation.

---

## ADR-003: Keep Python, TypeScript, and naive reference in lockstep with byte-identical fixtures

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

Python/NumPy, TS/typed arrays, `scripts/reference_impl.py`, shared schemas/models/patterns, generated fixtures, `scripts/verify.sh`. Strong synchronous claims; known `sequential`/`random`, expression, continuous, noise/init, schema/runtime, `randomize`, `fromDict`, `empty`, `n`, history issues. Original `cell_type`, `boundary.background`, `n sum`, `randomize`, nonfinite, `and()` etc claims inaccurate `P0-04`,`P1-05`–`P1-11`. No third engine/WASM currently.

### Decision

Keep three roles: independent implementations + independent naive oracle. **Do not translate one engine into another or merge tests to force agreement.** Keep `scripts/gen_fixtures.py` and `scripts/gen_rng_fixtures.py`, generated not hand-edited, `scripts/verify.sh` full gate; schema and runtime separately tested. Use `dtype`, `background`, `n==1`, `t=sum`, actual `randomize`, `step_back`, `reset/clear`, current history semantics. Do not claim unproven `sequential/random` parity. Keep synchronous scope explicit. No app source change in audit.

### Alternatives considered

- **Single source truth code generator:** pros less duplication; cons independent reference lost, language coupling; no.
- **Only Python + TS:** pros less work; cons no independent oracle; no.
- **Golden outputs generated from one engine only:** pros convenient; cons self-test; no.
- **Accept known parity caveats forever:** pros scope honest; cons not fix; possible but need explicit version. Not chosen as proof.
- **Silently fix app parity during research:** prohibited; no.

### Consequences

**Positive:** catches divergence, protects PRNG/precision, cross-language. **Negative:** double implementation, full-edge tests, no silent schema; known `P1`. **Risks:** `P1-07`–`P1-10`,`P1-05`,`P1-06`. **Validation:** no hand-edit; byte-identical regen; typecheck; Python+web tests; original reference; `scripts/verify.sh`; full gate; no external source copy. **Evidence:** `UCA-PY-TS`,`UCA-REFERENCE`,`UCA-FIXTURES`, `T-UCA-PY-TS`, `ADR-001`,`ADR-002`. No implementation.

---

## ADR-004: Preserve exact Mulberry32 and explicit PRNG-state semantics

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

Normative exact `Mulberry32`, seed0, no OS randomness, full-grid/order/draw counts, no reordering. Current `step_back` does not restore PRNG; `reset`, `clear`, `randomize` don’t reset RNG; `randomize` can consume draws; `fromDict` doesn’t restore RNG; no checkpoint. Original `randomize resets` is inaccurate `P0-04`. No GPU/worker RNG currently. External `CAX`, `Vivarium`, `CuPy`, `Numba`, `JAX`, `gpu-io` differ.

### Decision

**Preserve current exact Mulberry32 semantics; do not silently replace, reset, reorder, or re-key PRNG.** No change to seed, `randomize`, `reset`, `clear`, `step_back` in this proposal. If full reproducibility is added, **explicitly versioned** capture/restore `rngState`, seed, generation, update/order, model, init, draw policy; don’t conflate with grid `step_back`. `randomize` remains random draws + no implicit reset unless separate approved change. Worker/WASM/GPU must prove exact order; no async randomness. No current replay guarantee.

### Alternatives considered

- **Use native `crypto`, Numba/JAX/CuPy/GPU RNG:** pros platform; cons deterministic contract; no.
- **Reset PRNG on `clear/randomize/reset`:** pros simpler; cons silent output change; no.
- **Assume `step_back` restores RNG:** pros intuitive; cons false; no.
- **Change `randomize` to not draw:** pros predictable; cons semantic change; no.
- **Per-cell independent RNG for GPU:** pros parallel; cons current Mulberry32 order; separate version if ever.
- **Silently restore RNG in `fromDict`:** pros replay; cons not current; no.

### Consequences

**Positive:** stable stochastic scenes, testable full-grid order, no hidden random. **Negative:** no replay now; `clear/randomize` not full reset; no RNG restoration; `P0-04`. **Risks:** users assume rewind; worker order; noise/init. **Validation:** exact RNG fixtures; `randomize`,`reset`,`clear`,`step_back`,`fromDict`,`random`; no draw reorder; no OS; no silent PRNG; `scripts/verify.sh`. **Evidence:** `UCA-RNG`, `ADR-009`,`ADR-010`,`ADR-014`. No implementation.

---

## ADR-005: Treat sequential and random as distinct update semantics; prove parity before claims

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

`synchronous` reads previous; `sequential` row-major immediate; `random` Mulberry32 shuffle + immediate; no `asynchronous_random_subset`. Known Python stale padded boundary vs TS re-resolution, scalar/random boundary differences, continuous/expression, PRNG order, `n`, history. Original says same-mode only; original research sometimes overstates cross-engine. `CAX`, `CellPyLib`, `DynamicGrids`, `casim`, `GPU`, `worker` cannot assume parity.

### Decision

Treat `sequential` and `random` as **separate scientific semantics**, not performance variants. Keep no cross-mode comparison. **Do not claim Python↔TS `sequential/random` parity until cross-engine tests prove exact scope.** Do not use GPU/worker/sparse/bitpacking/SIMD to reorder updates or random draws. No silent conversion `random`→`synchronous`, `sequential`→`synchronous`. No async subset. Preserve current source differences until separately tested/fixed; no app implementation here. `ADR-004`,`ADR-009`.

### Alternatives considered

- **Call all updates “async immediate visibility” and ignore order:** pros broad; cons loses determinism; no.
- **Silently map sequential/random to synchronous:** pros speed; cons scientific change; no.
- **Only compare within same mode:** current safe; parity still `UNVERIFIED`.
- **Assume no boundary differences because synchronous tests green:** no.
- **Add random subset as alias:** no.
- **GPU parallel sequential:** no.

### Consequences

**Positive:** scientific correctness, no hidden acceleration, clear scientific use. **Negative:** slower scalar path; `P1-09`; no GPU; no simple cross-engine claim. **Risks:** known stale padding; order-sensitive random; boundary; noise. **Validation:** cross-engine tests same mode; sequential order; random permutation + PRNG; boundaries incl. `dead`; 3D; `n`; `r()`; immediate writes; no reorder; no random cross-mode output. **Evidence:** `UCA-UPDATE`,`UCA-SEQ-PARITY`, `T-UCA-SEQ`,`T-UCA-RANDOM`, `P1-09`. No implementation.

---

## ADR-006: Require a synchronous CPU fallback for worker and accelerated backends

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

UCA currently CPU single-threaded; no worker/GPU. External worker/WebGPU/WebGL/WASM examples still need correctness + fallback. `synchronous` baseline + `sequential/random`; PRNG; `MAX_CELLS`; rendering separate. No perf proof. `ADR-012` no GPU sequential/random.

### Decision

Any future worker/WebGPU/WebGL/WASM/SIMD/sparse backend must **keep a synchronous CPU reference and runtime-safe CPU fallback**. Default no automatic backend switching. CPU fallback output must match within current contract; no silent precision/PRNG change; structured fallback error; no silent degraded science. Worker fallback main-thread CPU per `ADR-007`; accelerated backend fallback current CPU. `sequential/random` stay CPU unless separately proven `ADR-005`. Fallback itself doesn’t restore semantics if current edge gaps remain. No implementation.

### Alternatives considered

- **GPU-only app:** pros speed; cons no fallback/browser/support; no.
- **Automatic silent backend selection:** pros convenience; cons nondeterminism; no.
- **CPU fallback but silently different precision/PRNG:** no.
- **Only worker no main-thread fallback:** no.
- **Fallback only tests not runtime:** no.
- **No fallback because current no backend:** current safe but doesn't define future; `ADR` requirement.

### Consequences

**Positive:** safe optional acceleration, reproducibility, broad support. **Negative:** extra code/testing, no default speed; no silent `N`. **Risks:** fallback output; environment; `P1-08`,`P1-09`. **Validation:** same fixtures on CPU/fallback/backend; output policy; runtime unsupported device; no silent; no COOP/COEP unless SAB; no perf claim. **Evidence:** `ADR-002`,`ADR-003`,`ADR-004`,`ADR-005`,`ADR-012`. No implementation.

---

## ADR-007: Optional one-module-worker + transferables; no SharedArrayBuffer by default

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

`web/src/workers` empty; no protocol; no worker; no SAB; main thread grid + renderer; no async engine. `PERFORMANCE_TECHNIQUES` proposes single worker; external `HexLife`, `Vivarium`, `cazala`, `LifeLab`, `GOLDE` examples; `HexLife` current canonical `P2-05`; no-license sources. Worker not total speed; output snapshots. `MAX_CELLS`, history memory. Current UCA no COOP/COEP.

### Decision

If implemented later, use **one dedicated module worker per simulation**, worker-owned model/grid/PRNG/history/scheduling, batched `step(n)`, structured commands/results, `requestId`, cancellation/cooperative chunking + hard terminate, `reset/clear/randomize/stepBack/setCell/applyPattern`, versioned protocol, render snapshots; **transferable `ArrayBuffer` + recycling**, start safe copy, main-thread CPU fallback `ADR-006`; no SAB/Atomics initially; no pool for one grid; pools only independent simulations/sweeps with proof; no COOP/COEP unless SAB; no output semantic change; no arbitrary scripts. No current worker. Not in this audit.

### Alternatives considered

- **Worker pool for one grid:** pros parallel; cons ordering/shared; no.
- **SAB shared mutable grid:** pros no copy; cons race/isolation; defer.
- **Copy only, no transfer:** safe baseline; not always speed.
- **Transfer without recycling:** pros simple; cons allocations; optional.
- **No cancellation:** no.
- **No fallback:** no.
- **OffscreenCanvas required:** no.
- **Reuse external no-license worker source:** no `ADR-016`.
- **Silent async `asynchronous_random_subset`:** no.

### Consequences

**Positive:** responsive UI, no paint blocking, simple safety, no SAB default. **Negative:** protocol complexity, memory, cancellation, no speed guarantee. **Risks:** order, reset/history, buffer ownership, race, output, fallback, `P1-09`. **Validation:** output parity main/worker; PRNG; order; batching; rendering; no memory growth; cancellation/reset/resize/history; no SAB; no silent semantics; real browser tests. **Evidence:** `UCA-NO-GPU`,`UCA-RENDER`, `PERFORMANCE`, `T-WORKER-TRANSFERABLE`,`T-SAB`,`T-WORKER-POOL`. No implementation.

---

## ADR-008: Keep dense bounded grid default; isolate sparse/unbounded/HashLife modes

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

UCA dense `int32/float32`, row-major, `MAX_CELLS`, no sparse/unbounded; 4 boundaries; PRNG full-grid order; history; rendering. `Golly`,`GOLDE`,`johnhw`,`golback`,`chopikus`,`DynamicGrids`,`CAX`,`GPU-CA`,`sysl`,`SIMD` etc. GPU/sparse not current. `HashLife` Life-only; no stochastic. Original `GPU-Cellular-Automata` confusion `P0-03`. No perf proof.

### Decision

Keep **dense bounded `synchronous` default** and current `MAX_CELLS`. Any sparse/unbounded/chunked/HashLife/bitpacked backend is **separate, explicit, versioned mode**, not silent replacement. Define output/boundary/order/state/random/history/cap/rendering/checkpoint semantics; no full-grid PRNG assumptions; output equality on finite dense tests; no claim general HashLife. Keep `periodic` finite torus not infinite. No app implementation. No unlicensed source. No performance assumption. `ADR-004`,`ADR-005`,`ADR-017`.

### Alternatives considered

- **Silently switch sparse when empty:** pros memory; cons PRNG/order/output; no.
- **Unbounded dense always:** no cap; no.
- **HashLife all rules:** no.
- **Ring shifts periodic shortcut:** no proof.
- **Bitpacked all states:** no float/stochastic; no.
- **Use Golly/GOLDE GPL code:** no `ADR-016`.
- **Remove `MAX_CELLS`:** no security/scope.
- **Chunk rendering same as simulation sparse:** no.

### Consequences

**Positive:** simplicity, predictable memory/order, no accidental semantics. **Negative:** no huge sparse current; no infinite; cap; no acceleration. **Risks:** no PRNG, boundary, rendering, serialization proof. **Validation:** dense output; explicit `background`; cap; PRNG; no silent `N`; memory; `ADR-017`. **Evidence:** `UCA-DENSE`,`UCA-CAP`, `T-SPARSE-ACTIVE-SET`,`T-CHUNKING`,`T-HASHLIFE-GENERAL`,`T-GOLLY-HASHLIFE`,`T-GOLDE-QUADTREE`. No implementation.

---

## ADR-009: Use staged output for synchronous and precise work semantics for immediate updates

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

Synchronous read previous write next. Python returns new + padded; TS `clone`. Sequential/random immediate visibility. Current Python `_step_cellwise` padded original + output `grid` and central update, no re-pad boundaries; TS `work` re-resolves; `P1-09`. DynamicGrids has `DoubleBuffer`,`UpdateCopy`,etc; GPU examples ping-pong; no app change. Rendering double buffer separate `ADR-011`. History snapshot separate. PRNG separate.

### Decision

Keep **staged output for `synchronous`**, no source/dest alias, no in-place source reading, no ordering changes. Keep **work array + immediate writes for sequential/random** and exact order; **do not claim two double-buffered implementations are equivalent**. Preserve Python/TypeScript actual differences until separately tested/fixed; no app change in this task. Any optimization must preserve read semantics and PRNG. `ADR-004`,`ADR-005`,`ADR-010`,`ADR-017`. No silent ring shift/sparse skipping.

### Alternatives considered

- **In-place synchronous update:** breaks read-previous; no.
- **Single work array for sequential as synchronous:** breaks immediate; no.
- **Assume Python/TS same padding:** current source no; no.
- **Re-pad all boundary on every cell as optimization without tests:** potentially fix but separate; no current.
- **Double buffer = history:** no.
- **Rendering ping-pong = simulation output swap:** no.
- **Reorder PRNG to use swap:** no.
- **Sparse skip to avoid copy:** no.

### Consequences

**Positive:** scientific correctness, no alias hazard, safe optimization. **Negative:** known Python padded difference `P1-09`; no full proof; no silent rewrite. **Risks:** alias, work/padded boundary, PRNG, history. **Validation:** source vs dest alias; order; boundaries incl. `dead`; no `re-pad` assumption; no PRNG reorder; output; no rendering conflation. **Evidence:** `UCA-SYNC`,`UCA-WORK-SYNC`,`UCA-SEQ-PARITY`, `T-UCA-DOUBLE-BUFFER-SYNC`,`T-RENDER-DOUBLE-BUFFER`, `T-DYNAMICGRIDS-RULES`. No implementation.

---

## ADR-010: Snapshot history + `step_back`; no silent PRNG rewind; separate replay/checkpoint

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

Full grid copy before each step; default64; `history_limit`/`historyLimit`; no source hard cap; `step_back`; no redo; no PRNG restore; no serialization. Python `_history`, TS history not frozen original; no full checkpoint. `step_back` isn’t reversible CA. `CAX Reversible`,`CellPyLib Reversible`,`js-revca`,`GOLDE`,`Golly` separate. No app change.

### Decision

Keep **full snapshot history + `step_back`**; default64 not silently claim hard cap; no implicit PRNG restore; no hidden RNG snapshot; no redo claim. If reproducible replay is added, **explicit versioned replay/checkpoint** per `ADR-014`, capture PRNG and order; **reversible CA separate**; no conflation with `step_back`. No app implementation. Current no guarantee `step_back` + `step` reproduces subsequent stochastic output. Memory policy explicit. No external source copy. `ADR-004`.

### Alternatives considered

- **Snapshot only grid and call replay proven:** no.
- **Restore PRNG silently with grid:** changes current; no.
- **Unbounded history:** memory; no.
- **Delta encoding now:** complexity; future.
- **Snapshot `rngState` without versioned schema:** no.
- **Reversible rule alias:** no.
- **Use `step_back` as undo redo both ways:** no current redo.
- **Persistent history in `toDict`:** no current; separate.

### Consequences

**Positive:** simple time-travel, no inverse rule requirement, known memory. **Negative:** memory `O(history*cells)`, no PRNG replay, no redo, no branch, no persistent; `P0-04`,`P1-11`. **Risks:** no cap source; mutable history; full replay inference. **Validation:** snapshot before step; order; `stepBack`; no RNG; history0; memory; no claim; no serialization. **Evidence:** `UCA-HISTORY`, `T-UCA-HISTORY`,`T-UCA-NO-REVERSIBLE`, `ADR-004`,`ADR-014`. No implementation.

---

## ADR-011: Separate simulation from rendering; retain Canvas2D baseline; optional rendering optimization

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

Web Canvas2D `renderGrid`, `ImageData`/`Uint32Array`, single `putImageData`, full redraw, rAF, zoom/pan, palette, `devicePixelRatio`, no GPU/worker/Offscreen; 3D2D slice. Simulation rate independent. No rendering bench. `docs/PERFORMANCE` says worker no total speed and Canvas2D at cap. External `OffscreenCanvas`, dirty, GPU rendering not UCA.

### Decision

Keep **simulation core independent from renderer**; current Canvas2D full redraw as safe baseline; no GPU/worker requirement; no semantic rendering backpressure. Optional later dirty rectangles, OffscreenCanvas, worker rendering, `willReadFrequently`, cache, viewport, highDPI, offscreen after measuring; output equivalence; **rendering speed separate from simulation speed**; no claim no perf measured. `ADR-007`,`ADR-013`,`ADR-017`. No app change.

### Alternatives considered

- **WebGL/WebGPU rendering required:** no.
- **Rendering worker required:** no.
- **OffscreenCanvas required:** no.
- **Dirty rect default:** no measured.
- **Simulation `rAF` tied to PRNG order:** no.
- **Render only grid no pure core:** no.
- **Couple rendering history to simulation checkpoint:** no.
- **Use GPU rendering as proof GPU compute:** no.

### Consequences

**Positive:** simple testable semantics, no GPU, current honest baseline. **Negative:** full redraw cost unknown; no rendering speed; no SAB. **Risks:** no rendering memory/FPS; no responsiveness proof. **Validation:** visual smoke; no rAF PRNG; no rendering semantics; memory; no FPS claims. **Evidence:** `UCA-CANVAS2D`,`UCA-RENDER`,`UCA-NO-GPU`, `T-UCA-CANVAS2D`,`T-RENDER-DIRTY`,`T-OFFSCREEN-CANVAS`. No implementation.

---

## ADR-012: Optional WebGPU/WebGL acceleration only for eligible synchronous modes; CPU fallback

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

No current GPU. WebGPU f32 + workgroups + atomics + device loss + CPU requirement; `Vivarium` MIT WebGPU-only, `gpu-io` MIT WebGL1/2 + ping-pong + fallback original, `gpu.js` MIT CPU fallback, `GOLDE` MIT packed, `bryanoliveira` MIT CUDA, `dcagigas` GPU-CA GPL, `FLAMEGPU` AGPL, `Golly Ready` GPL. `CAX` JAX GPU separate. Known int32/float32/PRNG/continuous differences. `GPU-CA` canonical conflict `P0-03`. No UCA perf. No license copy.

### Decision

**Optional prototype only for synchronous dense eligible rules**; no automatic backend; no sequential/random GPU; no silent precision/PRNG; no `fast-math`; no no-license code; no GPU-CA==bryanoliveira merge. Require current CPU reference + `ADR-006`, output equality, boundary/background, endian, workgroup overhang, storage limits, memory, device-loss recovery, real browser tests, no COOP/COEP unless SAB, no silent readback/render mixing. Start **not implemented**; no proof speed. If no output equivalence + measured benefit, don’t adopt. CPU fallback. `ADR-002`,`ADR-003`,`ADR-004`,`ADR-008`,`ADR-017`.

### Alternatives considered

- **GPU all UCA modes:** no.
- **Silently change PRNG to per-cell GPU RNG:** no.
- **Silently float16/X64/fast-math:** no.
- **Skip readback/fallback:** no.
- **Use no-license shaders:** no `ADR-016`.
- **Use GPL/AGPL external GPU engine:** no without review.
- **Automatic GPU:** no.
- **Rendering ping-pong = compute output:** no.
- **HashLife+GPU silently:** no.

### Consequences

**Positive:** potential optional speed later without core contamination. **Negative:** complexity, no current speed, no bit-exact claim, no sequential; no perf. **Risks:** `P1-08`,`P1-09`,`P1-12`, `P0-03`, `P1-07`. **Validation:** real WebGPU/WebGL devices; output; PRNG; float; boundaries; `continuous`; no silent; memory/startup/readback; CPU; no fastmath. **Evidence:** `T-WEBGPU-EXTERNAL`,`T-GPU-IO-FALLBACK`,`T-GPUJS-FALLBACK`, `UCA-PRECISION`,`UCA-RNG`. No implementation/adoption.

---

## ADR-013: Keep 3D engine semantics separate from current 2D rendering slice; no silent 3D changes

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

UCA dims1/2/3; 3D `[d,h,w]`, offsets,4 boundaries,13 rules; no4D. Known `centered` differs Python/TS, 3D patterns weak, `pattern` checks weak, `continuous`, `empty`, PRNG etc. `renderGrid` 3D2D slice `z=0`, no full3D viewer. External Ready/Golly/NetLogo/3D GPU separate. No rendering perf. No app change.

### Decision

Keep **3D simulation semantics independent** from rendering. Current **2D slice rendering** explicit; no silent pattern/centered/init changes; no full3D claim; no4D. Future full3D renderer/viewer/slice selection separate; pattern serialization 3D versioned; **cross-engine 3D tests before parity**; no GPU/sparse assumption; no app implementation. `ADR-002`,`ADR-011`,`ADR-014`. No output changes in this task.

### Alternatives considered

- **Silently center 3D patch x/y/z:** no.
- **Merge 3D pattern with2D without schema:** no.
- **Call 2D slice full3D:** no.
- **Add4D silently:** no.
- **Full3D renderer required for 3D engine:** no current.
- **GPU3D rendering proves simulation3D parity:** no.
- **Use `z=0` inference for patterns:** no.

### Consequences

**Positive:** honest scope, no accidental science. **Negative:** known `P1-10`; no full3D viewer. **Risks:** `centered`,pattern,continuous,noise; no replay; no render. **Validation:** shape; offsets; order; 3D boundaries; `n/t`; `r`; `g/x/y/z`; `centered`; `pattern`; output; slice; no silent. **Evidence:** `UCA-3D`,`UCA-RENDER`, `P1-10`,`T-3D-RENDER`. No implementation.

---

## ADR-014: Versioned serialization: model, grid, full checkpoint, and pattern formats are distinct

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

Model JSON schema; generated fixtures; `to_dict/from_dict`,`save/load`,`toDict/fromDict`; no PRNG/history; no full checkpoint; no external RLE/Life standard. `dtype`,`background`,`model`,`shape`,`generation`,`data`; Python/TS differences; `empty`,`from_array`, etc; no `source` full snapshot; no no-license pattern. `Golly`,`GOLDE`,`LifeWiki`,`CAX`,`Ready` not current. No app change.

### Decision

Keep **model serialization**, **grid snapshot**, **full replay checkpoint**, and **pattern interchange** separate and versioned. Current model JSON not equal full sim state; current grid JSON not equal replay. No silent format expansion; no claim `save/load` full checkpoint. Future full checkpoint `ADR-010/ADR-004`; `schema_version`; strict validation; model version; seed+RNG; order+generation; shape/dtype; history policy; initialization; no arbitrary code; no secret. Pattern RLE/Life1.05/MCL etc separate later + license + security + tests. No implementation. No no-license copy. `ADR-016`.

### Alternatives considered

- **Treat `toDict` as full checkpoint:** no.
- **Save history/RNG silently in `toDict`:** no.
- **Mix model JSON + grid + patterns + full replay:** no.
- **Adopt `.rle`/`.nlogo`/`.mcell` silently:** no.
- **No versioning:** no.
- **Arbitrary code in patterns:** no.
- **Use no-license patterns:** no.
- **`fromDict` silent default `game_of_life` cross-language:** current but full contract `UNVERIFIED`; no new claim.
- **Use `boundary.background`, `cell_type`, `n` sum:** no.

### Consequences

**Positive:** no false reproducibility, clean schema, no silent; safe migration. **Negative:** more formats; no full checkpoint; no external interop; `P1-11`. **Risks:** `P1-05`–`P1-10`,`P0-04`. **Validation:** round-trip; exact output; RNG; history; shape/dtype; unknown; nonfinite; no code; no silent; version; no untrusted. **Evidence:** `UCA-SERIALIZATION`,`UCA-STATE-SAVE`,`UCA-SCHEMA`, `ADR-004`,`ADR-010`. No implementation.

---

## ADR-015: No unsandboxed arbitrary-code plugins; safe expression + explicit capability boundary

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

No plugin current; restricted expression safe no eval; no model code. `CellPyLib` custom Python, `DynamicGrids` custom Julia, `CAX`, `Golly RuleLoader`, `Ready`, `CAX NCA`, `casim` Lua, `GPU-CA` runtime shaders, `FLAMEGPU`, no-license `HexLife` originals not safe. Original `and()`/`or()` error; `n` etc `P1-06`; no security audit. `MAX` caps not full sandbox. `ADR-001`.

### Decision

**No unsandboxed dynamic JS/Python/Lua/shell/shader plugins.** Keep restricted expression as only model-local custom rule; no eval; no property access; no assignment/function definition; no external modules; no source copy. Future extension only **explicit capability API**, versioned, trusted install, no network/FS/secrets, timeout/memory/step limits, structured errors, no silent code loading, license/security review, tests/fallback; core unaffected. No app implementation. No source-copy; `ADR-016`. No original `and()`/`or()` syntax claim. `n` not continuous sum. No silent `empty` inference. No arbitrary plugins in worker/WebGPU.

### Alternatives considered

- **Arbitrary model JS/Python/Lua:** no.
- **`eval` expression shortcut:** no.
- **`Golly RuleLoader` sandbox assumption:** no proof.
- **`casim` Lua = safe:** no.
- **Dynamic plugin with full FS/network:** no.
- **No security review:** no.
- **No-license plugin source:** no.
- **Plugin bypass fixtures:** no.
- **`and()`/`or()` functions:** actual keywords; no change.

### Consequences

**Positive:** safe model interchange, no code execution from data, no unsandboxed plugin; **Negative:** less flexible than external CA; no NCA/arbitrary; future sandbox complexity. **Risks:** resource exhaustion even safe expression; `MAX` not full; `P2-18`,`P1-07`. **Validation:** no eval; unknown names/functions; invalid grammar; no code; fuzz; DoS; no FS/net; no untrusted; no output. **Evidence:** `UCA-EXPRESSION`,`UCA-NO-PLUGIN`, `P1-06`,`P2-18`, `T-CAX-NCA`,`T-READY-RUNTIME-RULES`. No implementation.

---

## ADR-016: UCA license decision deferred; no implicit rights; no external source reuse before review

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** **UCA maintainers; explicit user approval required.**

### Context

UCA no root `LICENSE/COPYING/NOTICE`, no Python/web license metadata, no `NOTICE`, no legal review, no commits. `docs/SEMANTICS`,`shared`,`scripts`,`python`,`web` no explicit grant. `LICENSE_AND_SECURITY_REVIEW` says no UCA open-source inference; original recommended `Apache2/MIT` not applied. Original `ADOPTION_ROADMAP` says add license but no choice. `P0-01`. External licenses vary, conflicts `P0-02`,`P0-03`, `FlowLenia`,`GPU-CA`,`HexLife`,`casim`,`Golly`,`Ready`,`FLAMEGPU`,`NetLogo`,`GPU.js`,`CellPyLib`,`CAX`,`DynamicGrids`,`GOLDE`,`Sandspiel`,`js-revca`,`CellularAutomata`,`epiabm`,`GrowingNCA`, etc. No candidate code copied in my research. No no-license source. No license modifications.

### Decision

**Leave UCA license unresolved; no automatic MIT/Apache/proprietary selection; no app/source/license edits in this task.** Before sharing/copying UCA or external code/data, maintainer explicitly chooses policy + approves; add root `LICENSE`, package metadata, `NOTICE`, contributor/data rights in separate authorized change. Options **defer / proprietary-no-grant / permissive MIT or Apache2 / copyleft / dual** are alternatives, **none selected**. Current UCA treat no license = no reuse. External permissive reuse still requires exact version + raw license + attribution + no notice removal + transitive review; copyleft policy + legal; no-license no copying; independent concept reimplement separate but not automatic legal clearance; `ADR-003`,`ADR-015`. No commercial legal conclusion.

### Alternatives considered

- **Automatically add MIT/Apache:** no explicit approval; no.
- **Claim open source no license:** no.
- **Treat no license found = no license:** legal status nuanced; no copying safe anyway; no.
- **Copy no-license/copyleft external:** no.
- **Copy only MIT external without review:** no attribution/provenance/transitive; no.
- **Separate data/fixture license automatically:** no.
- **Recommended Apache2 in original = accepted:** original says suggested not applied; no.
- **License concepts instead of source:** no silent; no.

### Consequences

**Positive:** no accidental rights grant or external contamination; explicit human. **Negative:** no current reuse/distribution claim; no recommendation applied; `P0`. **Risks:** `NOT_LEGAL_REVIEWED`, no git history, contributor rights, patents/trademarks, third-party, generated data; no scanner. **Validation:** maintainer choice; root license; metadata; NOTICE; attribution; dependency/license scan; no untrusted; no auto. **Evidence:** `UCA-NO-LICENSE`,`UCA-SECURITY`, `P0-01`,`P0-02`,`P0-03`, `P1-01`,`P2-04`,`P2-05`,`P2-09`,`P2-18`. No implementation/change.

---

## ADR-017: Safe CPU/rendering optimization only after profiling, output equality, and memory measurement

**Status:** proposed. **Date:** 2026-12-01. **Deciders:** UCA maintainers.

### Context

UCA NumPy vectorized Python + TS scalar; no current measured worker/GPU/sparse; original local UCA table not reproduced; no rendering bench. Known parity `P1-08`,`P1-09`,`P1-05`,`P1-07`,`P1-12`,`P0-03`. `docs/PERFORMANCE` deliberate nonopts. External `DynamicGrids`,`TesseraGrid`,`CAX`,`GPU-CA`,`bryanoliveira`,`GOLDE`,`Golly`,`SIMD`,`CAX ~8x`,`CAX2000x`,`Sandspiel`,`GPU`,`WASM`,`SIMD`,`sparse`, etc claims not UCA. No perf claim in my audit. `ADR-002`,`ADR-003`,`ADR-004`,`ADR-009`.

### Decision

No optimization without **profiling first**, correctness first, output equality before speed, fixed workload, no PRNG/precision/order change, memory measurement, same hardware/version/rendering conditions, baseline and repeated comparison, no hidden no-license; no silent backend. CPU safe candidates can be evaluated separately (precomputed neighbor indices, hoisting, reuse scratch, contiguous arrays, cache tiling, SIMD, bitpacking narrow, WASM/native narrow) **only with tests**; rendering separate. No app implementation. No `CAX ~8x`,`CAX2000x`,`SIMD25x`,`GPU627x`,`TesseraGrid` etc as UCA. `ADR-017` no precise time/gain. `ADR-008`,`ADR-012` optional later. No external source copy `ADR-016`.

### Alternatives considered

- **Optimize before semantics/tests:** no.
- **Only speed no output:** no.
- **Only speed no memory:** no.
- **Project-reported external number as UCA estimate:** no.
- **Single-run timing:** no.
- **Change PRNG for speed:** no.
- **Silent precision:** no.
- **Silent sparse/HashLife/GPU:** no.
- **Copy no-license optimization:** no.
- **Worker for total speed without measure:** no.
- **Rendering speed = sim speed:** no.
- **No benchmark baseline:** no.

### Consequences

**Positive:** no regressions, honest scope, safe optional. **Negative:** more work, no promised speed, known gaps first. **Risks:** `P1`, no perf proof, no-license. **Validation:** `scripts/verify.sh`; Python+TS+reference; output; `int32/float32`; PRNG; no random reorder; memory; repeated; rendering; no silent; real hardware. **Evidence:** `UCA-PERF`,`PERFORMANCE-CLAIM-REGISTER`, `P1-12`,`P0-03`, `ADR-003`,`ADR-004`,`ADR-009`,`ADR-011`. No implementation.

---

## 18. Cross-ADR consistency and explicit non-actions

- **No ADR accepted.** No real ADR file in `docs/adr`; no app source modified; no implementation; no test/fixture modification; no original research edit; no package install; no external source copying; no candidate script execution; no license change; no PRNG change; no schema change; no precise time/perf estimate.
- **`synchronous`** reference `ADR-002`; **parity** `ADR-003`; **PRNG** `ADR-004`; **sequential/random** `ADR-005`; **CPU fallback** `ADR-006`; **worker** `ADR-007`; **dense vs sparse** `ADR-008`; **double buffering** `ADR-009`; **history rendering** `ADR-010`,`ADR-011`; **WebGPU** `ADR-012`; **3D** `ADR-013`; **serialization** `ADR-014`; **plugins** `ADR-015`; **UCA license** `ADR-016`; **safe CPU** `ADR-017`.
- **Current known caveats not silently repaired:** `P0-01` no license; `P0-02` FlowLenia; `P0-03` GPU-CA; `P0-04` PRNG research; `P0-05` scoring; `P1-01` casim; `P1-02` CAX; `P1-03` DynamicGrids; `P1-04` CellPyLib; `P1-05` schema; `P1-06` expression; `P1-07` strict; `P1-08` continuous; `P1-09` seq; `P1-10`3D; `P1-11` checkpoint; `P1-12` CAX perf; `P2`. `RESEARCH_QUALITY_AUDIT` remains source.
- **No claim `UCA no app bug` from research conflict.** Green `synchronous` tests + known `P1` edge issues coexist.
- **No claim external project proven UCA.** No external test run. No external perf reproduced. No license safe. No legal/security.
- **No `docs/adr/README` index** created; index is inside this file. Original `RESEARCH_SUMMARY` and `ADOPTION_ROADMAP` not edited.
