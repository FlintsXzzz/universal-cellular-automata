# Final roadmap — evidence-backed engineering plan

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Consolidation date:** 2026-12-03  
**Basis:** verified UCA baseline (`RESEARCH_CONSOLIDATION.md`), corrections (`CORRECTION_LOG.md`), and ADR dispositions (`ADR_DECISION_REGISTER.md`).  
**Rules:** no calendar dates or time estimates; no feature is approved by appearing here; complexity is engineering judgment; every item names a validation method.  
**Status vocabulary:** `Ready` (can start), `Blocked` (needs a decision or prerequisite), `Deferred` (not justified yet), `Experimental` (research/prototype only).

## P0 — Trust and project foundation

### P0-01 — Make the UCA licensing decision

| Field | Content |
|---|---|
| Priority | P0 |
| Objective | Resolve UCA's undefined distribution and reuse status. |
| Evidence | No root license file; no package license field; `CORRECTION_LOG.md` C-001; `FINAL_RESEARCH_AUDIT.md` §7. |
| Decision dependency | ADR-016. |
| Expected benefit | Removes legal ambiguity for users, contributors, and any future external reuse. |
| Complexity | Low technically; high governance impact. |
| Main risks | Choosing without dependency review; contributor expectations; incompatibility with future dependencies. |
| Prerequisites | Maintainer decision; dependency license inventory; legal review if needed. |
| Validation | A written decision, an approved license artifact, matching package metadata, and a dependency compatibility check. |
| Status | **Blocked — maintainer decision.** |

### P0-02 — Keep the corrected dossier as the single reference

| Field | Content |
|---|---|
| Priority | P0 |
| Objective | Prevent the corrected facts from drifting back into conflicting documents. |
| Evidence | Prior dossier had contradictory URLs, licenses, PRNG claims, schema claims, and scores. |
| Decision dependency | ADR-001 (contract-first), ADR-003 (lockstep evidence). |
| Expected benefit | One authoritative statement per fact; faster onboarding; fewer false adoption decisions. |
| Complexity | Low. |
| Main risks | Future edits reintroducing stale claims; duplicated facts across documents. |
| Prerequisites | `CORRECTION_LOG.md` and `RESEARCH_CONSOLIDATION.md` accepted as the reference. |
| Validation | A documentation check that greps for retired terms and verifies canonical URLs/licenses against the register. |
| Status | **Ready** (correction pass complete; maintenance ongoing). |

### P0-03 — Replace the project scoring methodology

| Field | Content |
|---|---|
| Priority | P0 |
| Objective | Produce a defensible comparison that does not mix direct engines, references, and libraries, and does not embed license compatibility in a numeric score. |
| Evidence | Table totals conflict with breakdowns; rank conflicts with totals; `casim` score built on wrong facts; `PROJECT_COMPARISON.md` scoring-correction block. |
| Decision dependency | ADR-017 (evidence discipline); no architecture ADR required. |
| Expected benefit | Adoption decisions can rely on stated criteria and evidence rather than false precision. |
| Complexity | Medium. |
| Main risks | Replacing one subjective score with another; overfitting weights; false precision. |
| Prerequisites | Separate categories; evidence labels; a documented tie policy; a decision on whether to score at all. |
| Validation | Recompute a sample; show sensitivity to alternative weights; confirm every criterion has a cited source or is marked `Assessment`. |
| Status | **Ready.** |

### P0-04 — Define the parity guarantee precisely

| Field | Content |
|---|---|
| Priority | P0 |
| Objective | State exactly which combinations are exact, tolerance-based, same-mode only, or untested. |
| Evidence | Synchronous int32 fixtures are exact; float32 uses `1e-6`; sequential/random are same-mode only; continuous boundaries differ; 3D patterns are partial. |
| Decision dependency | ADR-003, ADR-005. |
| Expected benefit | Prevents false “fully equivalent” claims and directs test effort. |
| Complexity | Low to document; medium to enforce. |
| Main risks | A guarantee that is broader than the fixtures; fixture regeneration masking a bug. |
| Prerequisites | Inventory of existing fixtures by rule/boundary/update/dimension. |
| Validation | A parity matrix with a test or explicit `UNTESTED` label for every cell. |
| Status | **Ready.** |

### P0-05 — Establish a Git baseline strategy

| Field | Content |
|---|---|
| Priority | P0 |
| Objective | Create a reliable version-control baseline without destroying untracked work. |
| Evidence | `## No commits yet on master`; all files untracked; no history to diff against. |
| Decision dependency | None. |
| Expected benefit | Reproducible reviews, safe rollback, and traceable corrections. |
| Complexity | Low. |
| Main risks | Accidentally staging generated fixtures or local artifacts; committing secrets; losing untracked files through careless cleanup. |
| Prerequisites | Maintainer review of what belongs in the repository; `.gitignore` review. |
| Validation | A first commit (or an explicit written decision not to commit) with a clean status and no generated or secret files. |
| Status | **Blocked — maintainer action.** This audit did not stage or commit. |

### P0-06 — Reconcile version metadata

| Field | Content |
|---|---|
| Priority | P0 |
| Objective | Make package, changelog, semantics, and web version labels consistent or explicitly mapped. |
| Evidence | Python 1.0.0; changelog v0.1.0; semantics v1.0; web 0.0.0 private. |
| Decision dependency | None. |
| Expected benefit | Removes ambiguity about what “1.0” means and which contract version a package implements. |
| Complexity | Low. |
| Main risks | Renaming a version can break consumers; changing the semantics version implies a contract change. |
| Prerequisites | Decide whether package version, contract version, and release label are separate concepts. |
| Validation | A version map in the docs and matching metadata after an approved change. |
| Status | **Ready** (documentation decision first). |

### P0-07 — Set an evidence-freshness policy

| Field | Content |
|---|---|
| Priority | P0 |
| Objective | Keep mutable external facts from silently going stale. |
| Evidence | Licenses, canonical URLs, and `pushed_at` values changed or were wrong within the dossier. |
| Decision dependency | ADR-017. |
| Expected benefit | Every external claim has an access date and a recheck trigger. |
| Complexity | Low. |
| Main risks | Rechecking too often; treating a stale check as current. |
| Prerequisites | A claim register with source, date, and owner. |
| Validation | Every external claim in the consolidation has a dated source; a scheduled or release-triggered recheck is documented. |
| Status | **Ready.** |

## P1 — Correctness and execution architecture

### P1-01 — Build the sequential/random parity matrix

| Field | Content |
|---|---|
| Priority | P1 |
| Objective | Determine where Python and TS agree or differ for immediate-visibility modes. |
| Evidence | Python mutates a padded array; TS re-resolves boundaries; same-mode tests only; known boundary caveats. |
| Decision dependency | ADR-005, ADR-009. |
| Expected benefit | Either a verified parity claim or a precise, documented divergence set. |
| Complexity | Medium. |
| Main risks | Fixtures that encode one engine's bug; boundary cases dominating the matrix. |
| Prerequisites | P0-04 parity definition; a fixture generator that can target update mode and boundary. |
| Validation | Per-combination fixtures; failures triaged as engine bug vs contract gap; no cross-mode comparison. |
| Status | **Done (2026-12-03).** 36 immediate-visibility cases (32 update-matrix + 4 expression `sequential`/`random`) run three-way. 10 Python periodic-boundary divergences and 12 stochastic draw-order divergences were found and fixed; final parity run is 106 `EXACT`, 9 `TOLERANCE`, 0 divergent. |

### P1-02 — Pin continuous boundary semantics

| Field | Content |
|---|---|
| Priority | P1 |
| Objective | Resolve Python padded vs TS skipped out-of-bounds behavior for `continuous`. |
| Evidence | Python pads exact background values; TS `readNeighbor` skips null OOB; no renormalization; `dead` + `continuous` parity not guaranteed. |
| Decision dependency | ADR-002, ADR-003. |
| Expected benefit | Removes a known parity gap in a scientific rule family. |
| Complexity | Medium. |
| Main risks | Changing one engine's results; invalidating existing fixtures. |
| Prerequisites | A written decision on the intended boundary value and normalization. |
| Validation | Cross-engine fixtures for `dead`, `periodic`, `reflective`, and `clamp` continuous cases; float32 tolerance checks. |
| Status | **Done — tested, no divergence (2026-12-03).** Four Lenia boundary cases (10×10, 4 generations) pass at `1e-6`; no result changed. The structural difference (Python pads exact background, TS skips OOB without renormalisation) remains documented as a latent risk outside the tested sizes, not an observed divergence. |

### P1-03 — Add explicit PRNG state export/restore

| Field | Content |
|---|---|
| Priority | P1 |
| Objective | Make stochastic state reproducible without silently changing reset/undo semantics. |
| Evidence | Mulberry32 is exact; no state serialization; `step_back` does not restore RNG; `randomize` consumes draws. |
| Decision dependency | ADR-004, ADR-010, ADR-014. |
| Expected benefit | Enables honest checkpointing and replay. |
| Complexity | Medium. |
| Main risks | Exposing a “rewind” that users mistake for undo; format churn. |
| Prerequisites | P0-04 parity definition; agreement on checkpoint scope. |
| Validation | State round-trip tests; replay equality for stochastic rules; documented distinction between undo and checkpoint restore. |
| Status | **Done in the working tree (uncommitted), re-verified 2026-12-07.** Additive `seed` + `rngState`; explicit u32 restore; no `step_back` rewind; no history; contract §9; targeted tests; Python 483 (+5 skipped) and web 307 green; three-way parity green; `scripts/verify.sh` not rerun; no schema change. Commit the feature before relying on HEAD. |

### P1-04 — Harden validation and error reporting

| Field | Content |
|---|---|
| Priority | P1 |
| Objective | Align runtime validation with the schema and make rejection behavior predictable. |
| Evidence | Partial `additionalProperties`; no full JSON Schema runtime; `json.loads` accepts `NaN`/`Infinity`; `rule.type` is any string at schema level. |
| Decision dependency | ADR-001, ADR-014. |
| Expected benefit | Fewer malformed models accepted; clearer errors; better cross-language consistency. |
| Complexity | Medium. |
| Main risks | Breaking existing valid models; rejecting files that previously loaded; over-strictness. |
| Prerequisites | Inventory of accepted model shapes; decision on non-finite numbers. |
| Validation | Table-driven invalid-input tests; Python/TS error-code parity; no silent coercion. |
| Status | **Ready.** |

### P1-05 — Decide worker adoption from measurement

| Field | Content |
|---|---|
| Priority | P1 |
| Objective | Determine whether main-thread simulation causes visible blocking on target grids. |
| Evidence | No worker implementation; empty `web/src/workers/`; no profiling evidence in the dossier. |
| Decision dependency | ADR-006, ADR-007. |
| Expected benefit | Avoids building a complex worker layer without a measured problem, or justifies it with evidence. |
| Complexity | Low for a profiling spike; high for implementation. |
| Main risks | Micro-benchmarks that do not reflect UI jank; worker overhead dominating small grids. |
| Prerequisites | P2-01 benchmark methodology; browser profiling on representative models. |
| Validation | Main-thread long-task and frame-time measurements; a written go/no-go with thresholds. |
| Status | **Deferred** until profiling exists. |

### P1-06 — Define the synchronous fallback contract

| Field | Content |
|---|---|
| Priority | P1 |
| Objective | Guarantee that any future backend falls back to the reference path without changing results. |
| Evidence | No backend exists; ADR-006 recommends the principle. |
| Decision dependency | ADR-006. |
| Expected benefit | Prevents backend-specific semantics from fragmenting the contract. |
| Complexity | Low to specify; medium to test. |
| Main risks | Untested fallback paths; silent precision changes. |
| Prerequisites | P0-04 parity definition. |
| Validation | Same fixtures with backend on/off; explicit fallback tests. |
| Status | **Ready.** |

### P1-07 — Specify state ownership for a future worker

| Field | Content |
|---|---|
| Priority | P1 |
| Objective | Decide who owns the grid, PRNG, history, and rendering state if a worker is introduced. |
| Evidence | Main-thread ownership today; no worker; transferables and history snapshots create aliasing risk. |
| Decision dependency | ADR-007, ADR-010. |
| Expected benefit | Prevents stale grids, double mutation, and detached-buffer bugs. |
| Complexity | Medium. |
| Main risks | Copying instead of transferring (cost) or transferring a live buffer (detachment). |
| Prerequisites | P1-05 go decision. |
| Validation | A state-ownership diagram; cancellation/reset/resize tests; buffer-recycling leak checks. |
| Status | **Deferred** with worker adoption. |

### P1-08 — Specify 3D centering and pattern semantics

| Field | Content |
|---|---|
| Priority | P1 |
| Objective | Remove the Python/TS asymmetry for 3D centering and pattern placement. |
| Evidence | Python centered uses z; TS uses x/y; patterns are not fully 3D; studio renders a slice. |
| Decision dependency | ADR-013. |
| Expected benefit | Enables a defensible 3D parity claim and prevents silent placement changes. |
| Complexity | Medium. |
| Main risks | Changing existing 3D model behavior; ambiguous coordinate conventions. |
| Prerequisites | A written coordinate/centering specification. |
| Validation | 3D fixtures for centered/pattern/boundary cases in both engines. |
| Status | **Ready.** |

## P2 — Performance and usability

### P2-01 — Establish a reproducible benchmark protocol

| Field | Content |
|---|---|
| Priority | P2 |
| Objective | Make UCA performance claims repeatable and comparable. |
| Evidence | `scripts/bench.py` exists with warmups and p95; external claims are unreproduced; no CI perf gate. |
| Decision dependency | ADR-017. |
| Expected benefit | Trustworthy local numbers and a baseline for optimization decisions. |
| Complexity | Medium. |
| Main risks | Hardware noise; comparing different modes; measuring setup instead of step time. |
| Prerequisites | Fixed workloads, versions, seeds, and environment capture. |
| Validation | Re-run the protocol twice with reported variance; publish methodology and raw results. |
| Status | **Ready.** |

### P2-02 — Measure history and grid memory

| Field | Content |
|---|---|
| Priority | P2 |
| Objective | Quantify memory use for representative `history_limit`, shape, and dtype combinations. |
| Evidence | History defaults to 64 and is configurable; snapshots copy grids; no measurement in the dossier. |
| Decision dependency | ADR-010, ADR-017. |
| Expected benefit | Prevents out-of-memory surprises on the 8 GB development host and in browsers. |
| Complexity | Low. |
| Main risks | Measuring only Python, not the browser; ignoring peak allocation. |
| Prerequisites | P2-01 protocol. |
| Validation | A memory table with peak/steady values and the exact configuration. |
| Status | **Ready.** |

### P2-03 — Profile rendering and decide on incremental redraw

| Field | Content |
|---|---|
| Priority | P2 |
| Objective | Determine whether Canvas2D full redraw is a bottleneck on target grids. |
| Evidence | `renderGrid` uses a single `putImageData`; no rendering benchmark; no dirty rectangles. |
| Decision dependency | ADR-011, ADR-017. |
| Expected benefit | Avoids premature renderer complexity or justifies a targeted optimization. |
| Complexity | Medium. |
| Main risks | Optimizing the wrong layer; visual artifacts from dirty rectangles. |
| Prerequisites | P2-01 protocol; browser profiling. |
| Validation | Frame-time measurements before/after; pixel-equality checks. |
| Status | **Ready.** |

### P2-04 — Measure large-grid responsiveness

| Field | Content |
|---|---|
| Priority | P2 |
| Objective | Understand where the UI stops feeling responsive as grid size grows. |
| Evidence | Dense grids up to `2^24` cells; no UI responsiveness measurement; worker deferred. |
| Decision dependency | ADR-007, ADR-017. |
| Expected benefit | A factual basis for worker, rendering, or grid-limit decisions. |
| Complexity | Medium. |
| Main risks | Confusing simulation time with render time; testing only one browser. |
| Prerequisites | P2-01, P2-03. |
| Validation | A grid-size × model × browser responsiveness table with frame/long-task metrics. |
| Status | **Ready** after P2-01/P2-03. |

### P2-05 — Optimize dense stepping only after profiling

| Field | Content |
|---|---|
| Priority | P2 |
| Objective | Improve synchronous CPU throughput without changing outputs. |
| Evidence | Vectorized NumPy and typed-array TS paths exist; no profile identifying a specific bottleneck. |
| Decision dependency | ADR-017. |
| Expected benefit | Faster stepping with a measured, bounded change. |
| Complexity | Medium to high. |
| Main risks | Semantic drift; micro-optimizations that do not generalize; maintenance burden. |
| Prerequisites | P2-01 baseline; output-equality harness. |
| Validation | Before/after benchmark and byte-identical/tolerance-equal outputs on the full fixture set. |
| Status | **Deferred** until a profile identifies the bottleneck. |

### P2-06 — Design checkpoint and replay formats

| Field | Content |
|---|---|
| Priority | P2 |
| Objective | Separate model, grid snapshot, full checkpoint, and replay formats with versioning. |
| Evidence | Current `to_dict` is a snapshot; no RNG/history/replay; ADR-014. |
| Decision dependency | ADR-004, ADR-010, ADR-014. |
| Expected benefit | Honest persistence and reproducibility without overloading the current API. |
| Complexity | Medium. |
| Main risks | Format proliferation; migration burden; false reproducibility if fields are missing. |
| Prerequisites | P1-03 PRNG state; P0-04 parity definition. |
| Validation | Round-trip tests per format; unknown-version rejection; cross-engine load tests. |
| Status | **Ready** (design only). |

## P3 — Advanced capabilities

### P3-01 — Prototype WebGPU/WebGL for eligible synchronous rules

| Field | Content |
|---|---|
| Priority | P3 |
| Objective | Evaluate browser GPU compute only where semantics allow it. |
| Evidence | No GPU implementation; external references only; no UCA benchmark or parity harness. |
| Decision dependency | ADR-012, ADR-006, ADR-017. |
| Expected benefit | Potential speedup on large synchronous dense grids. |
| Complexity | High. |
| Main risks | Precision/ordering divergence; browser/device gaps; a second implementation to maintain. |
| Prerequisites | P2-01 benchmark; P1-06 fallback; per-rule parity harness. |
| Validation | CPU/GPU output equality per rule; device/browser matrix; measured speedup with transfer costs included. |
| Status | **Deferred.** |

### P3-02 — Add sparse/unbounded as a separate mode

| Field | Content |
|---|---|
| Priority | P3 |
| Objective | Support sparse or unbounded worlds without changing the dense contract. |
| Evidence | Dense bounded default; no sparse implementation; ADR-008. |
| Decision dependency | ADR-008, ADR-014. |
| Expected benefit | Better memory behavior for sparse populations and very large worlds. |
| Complexity | High. |
| Main risks | Different draw order/boundary semantics; duplicated rule logic; hidden mode switching. |
| Prerequisites | A separate semantics document and fixtures; explicit model/API selection. |
| Validation | Mode-specific fixtures and invariants; no cross-mode equality claim; memory measurements. |
| Status | **Deferred.** |

### P3-03 — Build a full 3D renderer

| Field | Content |
|---|---|
| Priority | P3 |
| Objective | Render 3D volumes beyond the current 2D slice. |
| Evidence | Studio renders `z=0`; 3D engine support exists; no volume renderer. |
| Decision dependency | ADR-013, ADR-011. |
| Expected benefit | Usable inspection of 3D simulations. |
| Complexity | High. |
| Main risks | Performance; interaction complexity; confusing slice and volume views. |
| Prerequisites | P1-08 3D semantics; a rendering design. |
| Validation | Visual correctness on known 3D patterns; performance measurement; slice/volume consistency. |
| Status | **Deferred.** |

### P3-04 — Evaluate NCA/JAX integration as a separate research track

| Field | Content |
|---|---|
| Priority | P3 |
| Objective | Explore neural/differentiable CA without contaminating the normative engine. |
| Evidence | CAX/NCAtorch references; NCA is a separate subcategory; no UCA integration. |
| Decision dependency | ADR-001, ADR-008. |
| Expected benefit | Research capability without changing the core contract. |
| Complexity | High. |
| Main risks | Dependency weight; GPU/JAX requirements; semantic drift. |
| Prerequisites | A separate package boundary and data contract. |
| Validation | Reproducible training/inference examples; no change to UCA fixtures. |
| Status | **Experimental.** |

### P3-05 — Design a sandboxed plugin capability API

| Field | Content |
|---|---|
| Priority | P3 |
| Objective | Allow richer extensions without unsandboxed arbitrary code. |
| Evidence | Restricted expression language only; no plugin registry; ADR-015. |
| Decision dependency | ADR-015. |
| Expected benefit | Extensibility with a bounded security and determinism surface. |
| Complexity | High. |
| Main risks | Sandbox escapes; non-deterministic plugins; cross-language API mismatch. |
| Prerequisites | A threat model; capability constraints; cross-engine design. |
| Validation | Sandbox tests; determinism tests; no network/filesystem access by default. |
| Status | **Deferred / Experimental.** |

### P3-06 — Evaluate HashLife for Life-like rules

| Field | Content |
|---|---|
| Priority | P3 |
| Objective | Support very-large-generation Life-like simulation without changing general CA semantics. |
| Evidence | Golly/GOLDE references; Life-specific; no UCA implementation. |
| Decision dependency | ADR-008. |
| Expected benefit | Dramatic speedup for a narrow rule family. |
| Complexity | High. |
| Main risks | Life-only assumptions; incompatible with general rules; memory/complexity. |
| Prerequisites | A separate mode and a clear rule-family boundary. |
| Validation | Known Life patterns and generation counts; output equality against the dense engine for bounded cases. |
| Status | **Deferred.** |

## Sequencing

1. **P0 first:** licensing decision, Git baseline, parity definition, scoring revision, version labels.
2. **P1 correctness:** parity matrix, continuous boundary, PRNG state, validation, 3D semantics.
3. **P2 measurement:** benchmark protocol, memory, rendering, responsiveness, checkpoint design.
4. **P3 only with evidence:** GPU, sparse, full 3D, NCA, plugins, HashLife.

## What not to do

- Do not add a license without the maintainer's explicit decision.
- Do not claim full parity, full 3D, worker offload, GPU acceleration, or full checkpointing.
- Do not use external performance numbers as UCA results.
- Do not replace the dense engine with sparse/HashLife by default.
- Do not add unsandboxed plugins.
- Do not optimize without a baseline and output-equality checks.
- Do not stage, commit, reset, clean, or delete the untracked baseline without maintainer approval.
