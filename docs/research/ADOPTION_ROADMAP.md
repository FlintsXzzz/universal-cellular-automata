# Adoption roadmap

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

## 1. Recommendation in one paragraph

Keep UCA's current normative contract and verify pipeline. Build on **CellPyLib** for Python-only API ideas, **DynamicGrids.jl** for rule/grid architecture, **GOLDE** for sparse HashLife techniques, **js-revca** for reversible CA, **CAX** for JAX/AI research, and **Vivarium/gpu-io** for browser GPU architecture. Do not copy source from projects with unclear licensing. UCA's own license is **undecided**; no license is selected or changed by this dossier. First fix correctness and add safe optimization flags, then add workers, then evaluate WebGPU only behind equivalence tests and benchmarks. Put feature scope in a separate feature track.

Evidence status: UCA baseline verified; external source observations cited to `REFERENCES.md`; lane recommendations are judgments, not external endorsements. Snapshot date: **2026-12-01**.

---

## 2. Immediate prerequisite: licensing decision (maintainer-owned)

This should precede any code adoption. **This dossier does not select a license and must not modify license files or package metadata.**

1. The maintainer must decide whether and how to license UCA. Public visibility alone grants no reuse rights.
2. Neutral options to evaluate include MIT, Apache-2.0, BSD-3-Clause, MPL-2.0, and GPL-3.0; trade-offs are summarized in `FINAL_RESEARCH_AUDIT.md` and ADR-016. No option is recommended as a decision here.
3. If a license is approved, add `LICENSE`, `COPYING`, or `LICENSE.txt` at root and matching package metadata in a separate, approved change.
4. Keep `NOTICE`, if selected, for attribution.
5. Inventory any future vendored code. Preserve upstream copyright and license notices.
6. Do not vendor from no-license, AGPL, or unclear projects.

Until the maintainer decides, classify UCA's own distribution license as **Unknown**, not as open source.

---

# Phase 0 — harden current semantics

**Goal:** make UCA safer to extend without changing outputs.

**Prerequisites:** current `docs/SEMANTICS.md`; `scripts/verify.sh`; no feature expansion.

**Changes:**

- Document sequential/random parity gaps already identified in `FEATURE_GAP_ANALYSIS.md`.
- Clarify exact expression language behavior for Python vs TypeScript.
- Add tests for boundary handling in sequential/random modes, especially `reflective` and `dead`.
- Add Python/TypeScript tests for 3D padding and scalar callbacks.
- Add deterministic tests for `clear`, `randomize`, `reset`, `step_back`, history, and RNG state.
- Fix documented issues only when a test demonstrates the bug; contract changes require versioning.
- Add security/CI checks without adding formatter or lint policy to application code.
- Add SBOM generation and dependency review in CI once a license is selected.

**Acceptance criteria:**

- `scripts/verify.sh` green.
- New tests fail before a targeted bug fix and pass after.
- No unexplained change in shared fixtures.
- Any contract change updates `SEMANTICS.md`, fixtures, Python, TypeScript, and reference implementation together.

**Estimated work:** small to medium. No specific hour estimate is justified.

---

# Phase 1 — safe CPU optimizations

**Goal:** improve synchronous performance without changing output.

**Candidate work:**

1. Precomputed neighbor index tables for repeated boundary handling.
2. Cache neighborhood offsets and hoist invariants.
3. Cache-line/block-tiled processing for large grids.
4. SIMD-friendly dense synchronous kernels.
5. Typed-array row reuse and render buffer reuse.
6. `willReadFrequently` for Canvas2D if profiling supports it.
7. Optional bit-packed two-state Life/Generations backend.
8. Reuse padded buffers if semantics remain unchanged.

**Explicit non-goal:** do not change random draw order or immediate-visibility semantics.

**Acceptance criteria:**

- int32 bit-exact output.
- float32 within 1e-6.
- all shared fixtures byte-identical after regeneration.
- benchmark improvement measured on the same hardware.
- memory use measured before and after.
- sequential/random outputs unchanged.

**Evidence:** UCA `docs/PERFORMANCE.md`; DynamicGrids.jl processors; TesseraGrid methodology; bit-packed CA references. See `PERFORMANCE_TECHNIQUES.md`.

---

# Phase 2 — web worker + transferable buffers

**Goal:** preserve responsive UI without changing simulation semantics.

**Current status:** `web/src/workers/` exists but is empty; rendering is not offloaded.

**Design:**

```text
main thread                              worker
----------                              ------
send model + commands  ->               owns simulation
receive transferable buffers <-         renders requested snapshot
```

**Rules:**

- One worker first; no worker pool.
- Transfer buffers rather than clone.
- Reuse buffers; do not leak or accidentally share.
- Do not use SharedArrayBuffer initially.
- Keep renderer behavior equivalent.
- Preserve PRNG order.
- Make cancellation, reset, resize, and history behavior explicit.
- Keep main-thread fallback for unsupported environments.

**Acceptance criteria:**

- paint is no longer blocked by stepping.
- no semantic difference vs worker-off mode.
- all web tests and visual smoke tests pass.
- memory does not grow per step.
- main-thread and worker outputs match fixtures.

**Evidence:** UCA current rendering code; Vivarium worker/transferable patterns; HexLife-style recycling; OffscreenCanvas references. No claim that workers improve raw throughput.

---

# Phase 3 — sparse/unbounded optional backend

**Goal:** support huge sparse worlds without breaking dense semantics.

**Design:**

- Keep dense `MAX_CELLS = 2^24` mode as default.
- Add a separate `SparseBackend` behind existing model API.
- Keep normative boundary behavior explicit.
- Do not use sparse mode for stochastic models unless random draw order is redefined and tested.
- Do not claim dense compatibility for HashLife unless exact output is proven.

**Candidate reference:** GOLDE HashLife (MIT). License and technique reviewed separately; no source copied.

**Acceptance criteria:**

- sparse output matches dense reference on finite test grids.
- unbounded mode has explicit boundary semantics.
- reversible mode has inverse tests.
- performance is measured on genuinely sparse cases.
- dense mode remains unaffected.

---

# Phase 4 — WebGPU/WebGL evaluation

**Goal:** evaluate acceleration only where semantics allow it.

**Candidate architecture:**

```text
CPU dense                     default
CPU sequential/random         keep
sync-only GPU backend         optional
GPU + CPU PRNG fallback       later, explicitly versioned
```

**Candidate references:** Vivarium WebGPU (MIT), gpu-io WebGL2/WebGL1 (MIT), GOLDE (MIT), gpu-io dormant status noted.

**Rules:**

- No automatic backend selection until equivalence is proven.
- No silent float precision differences.
- No random mode on GPU unless PRNG and draw order are redefined.
- No GPU in sequential/random mode.
- Fall back safely to CPU on unsupported devices.
- Run real-browser tests, not only unit tests.

**Acceptance criteria:**

- output equivalence on real devices.
- benchmark improvement on target hardware.
- memory and startup cost measured.
- no requirement for hidden shader source or no-license code.
- no COOP/COEP unless actually needed for SharedArrayBuffer.

---

# Phase 5 — optional accelerated/scientific backends

**Goal:** add advanced use cases without burdening core UCA.

**Options:**

1. **WebAssembly backend** for synchronous hot kernels.
2. **JAX backend** for NCA/research use; keep UCA core independent.
3. **CUDA/OpenCL backend** for trusted native targets; not default web.
4. **HashLife backend** for Life-only sparse cells.
5. **Reversible CA mode** using js-revca-style Margolus; separate semantics.

**Acceptance criteria:**

- separate backend, no silent mode switch.
- exact PRNG or explicitly documented PRNG change.
- separate fixtures per backend.
- no new license conflict.
- benchmarks on target hardware.

---

# Separate feature track: scientific and novel CA

These are **not** backend changes. Each needs new semantics and tests.

| Feature | Recommendation |
|---|---|
| Reversible CA | prototype after worker phase; use js-revca (MIT) as reference; separate inverse tests |
| Margolus partitioning | separate update mode; not current sequential/random |
| Continuous Lenia-style CA | current `continuous` exists; add tests and pinned examples; don't call it scientifically validated |
| FlowLenia | **NO_LICENSE_FOUND**; research reading only; do not copy source or alter UCA contract silently |
| Neural CA | separate JAX/NCA integration; not core |
| MarkovJunior/WFC | separate constraint-generation module; not same engine |
| Stochastic epidemiology | current `epidemic` exists; keep separate from scientifically validated models |
| Spatial agent CA | FLAMEGPU-style only if needed; separate agent engine |
| Rule discovery/GP | separate analysis module with leakage controls and reproducible seeds |
| Model registry | explicit schema, signatures, provenance, license; no remote code execution by default |

---

# Priority order

1. Maintainer licensing decision (no license selected by this dossier).
2. Fix verified parity bugs with tests.
3. Add CI, SBOM, dependency policy.
4. Safe synchronous CPU optimizations.
5. Worker + transferables.
6. Sparse/HashLife optional backend.
7. WebGPU/WebGL optional backend.
8. JAX/WASM optional backend.
9. Scientific feature track.

---

# Explicitly rejected shortcuts

- Don't copy no-license code.
- Don't assume UCA is permissive or copy copyleft code before the maintainer's license decision.
- Don't remove `scripts/verify.sh`.
- Don't hand-edit generated fixtures.
- Don't silently change PRNG or float32 behavior.
- Don't use GPU for sequential/random.
- Don't enable SharedArrayBuffer without isolation.
- Don't add feature flags without contract tests.
- Don't claim performance without benchmarks.
- Don't execute candidate scripts during research.

---

# Links

- `LICENSE_AND_SECURITY_REVIEW.md`
- `PERFORMANCE_TECHNIQUES.md`
- `FEATURE_GAP_ANALYSIS.md`
- `ARCHITECTURE_DEEP_DIVE.md`
- `REFERENCES.md`
