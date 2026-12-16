# Correction log — UCA research dossier

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Correction pass:** 2026-12-03  
**Scope:** corrections to the existing `docs/research/` dossier after independent primary-source revalidation. This log is the authoritative record of what changed and why. Original audit documents are preserved as historical records with banners; their conclusions were not silently rewritten.  
**Safety:** no application source, tests, fixtures, package metadata, or license files were modified. No package was installed and no candidate code was copied. Git remains `master` with no commits and all files untracked.

## Status vocabulary

| Status | Meaning |
|---|---|
| `CORRECTED` | Original statement was factually wrong and has been replaced with an evidence-backed statement. |
| `QUALIFIED` | Original statement was partly right but overstated, ambiguous, or missing scope; it now carries limits. |
| `RETAINED` | Independent verification confirmed the original statement; no correction needed. |
| `SUPERSEDED` | Original statement is historical; a newer record is authoritative. |
| `DEFERRED` | Decision cannot be made on current evidence; a trigger for revisiting is recorded. |

## Summary table

| ID | Topic | Original document(s) | Audit finding | Status | Superseding record |
|---|---|---|---|---|---|
| C-001 | UCA has no license; no license selected | `LICENSE_AND_SECURITY_REVIEW.md`, `ADOPTION_ROADMAP.md`, `RESEARCH_SUMMARY.md` | P0-01 | `QUALIFIED` | ADR-016; this log |
| C-002 | FlowLenia canonical repo and license | `LICENSE_AND_SECURITY_REVIEW.md`, `REFERENCES.md`, `ARCHITECTURE_DEEP_DIVE.md`, `FEATURE_GAP_ANALYSIS.md`, `RESEARCH_SUMMARY.md`, `PROJECT_CATALOGUE.json` | P0-02 | `CORRECTED` | §C-002 |
| C-003 | GPU-Cellular-Automata canonical repo | `LICENSE_AND_SECURITY_REVIEW.md`, `REFERENCES.md`, `PERFORMANCE_TECHNIQUES.md`, `PROJECT_CATALOGUE.json` | P0-03 | `CORRECTED` | §C-003 |
| C-004 | `casim` identity and stack | `PROJECT_COMPARISON.md`, `LICENSE_AND_SECURITY_REVIEW.md`, `PROJECT_CATALOGUE.json` | P1-01 | `CORRECTED` | §C-004 |
| C-005 | HexLife canonical repo | `REFERENCES.md`, `PERFORMANCE_TECHNIQUES.md`, `LICENSE_AND_SECURITY_REVIEW.md` | P2-05 | `CORRECTED` | §C-005 |
| C-006 | Project scores and rank conflicts | `PROJECT_COMPARISON.md`, `PROJECT_CATALOGUE.json` | P0-05 | `QUALIFIED` | §C-006 |
| C-007 | PRNG reset semantics | `UCA_ENGINE_BASELINE.md`, `OPEN_SOURCE_LANDSCAPE.md`, `RESEARCH_SUMMARY.md` | P0-04 | `CORRECTED` | §C-007 |
| C-008 | `dtype` and top-level `background` | `UCA_ENGINE_BASELINE.md`, `FEATURE_GAP_ANALYSIS.md` | P1-05 | `CORRECTED` | §C-008 |
| C-009 | Expression `n`, `t`, `g`, `r()` | `UCA_ENGINE_BASELINE.md`, `OPEN_SOURCE_LANDSCAPE.md`, `FEATURE_GAP_ANALYSIS.md` | P1-06 | `CORRECTED` | §C-009 |
| C-010 | Schema strictness | `LICENSE_AND_SECURITY_REVIEW.md`, `UCA_ENGINE_BASELINE.md`, `FEATURE_GAP_ANALYSIS.md` | P1-07 | `CORRECTED` | §C-010 |
| C-011 | History limit is not a hard cap | `UCA_ENGINE_BASELINE.md`, `PERFORMANCE_TECHNIQUES.md`, `RESEARCH_SUMMARY.md`, `PROJECT_CATALOGUE.json` | P1-05 | `CORRECTED` | §C-011 |
| C-012 | Snapshot vs checkpoint vs replay | `UCA_ENGINE_BASELINE.md`, `PERFORMANCE_TECHNIQUES.md` | P1-11 | `QUALIFIED` | §C-012 |
| C-013 | Python/TS parity scope | `RESEARCH_SUMMARY.md`, `PROJECT_COMPARISON.md` | P1-08, P1-09 | `QUALIFIED` | §C-013 |
| C-014 | CAX source paths | `PROJECT_CATALOGUE.json`, `REFERENCES.md` | P1-02 | `CORRECTED` | §C-014 |
| C-015 | DynamicGrids.jl source paths | `PROJECT_CATALOGUE.json` | P1-03 | `CORRECTED` | §C-015 |
| C-016 | CellPyLib source paths | `PROJECT_CATALOGUE.json` | P1-04 | `CORRECTED` | §C-016 |
| C-017 | CAX “independent ~8×” performance claim | `PERFORMANCE_TECHNIQUES.md`, `PROJECT_CATALOGUE.json` | P1-12 | `QUALIFIED` | §C-017 |
| C-018 | Non-finite JSON acceptance | `PERFORMANCE_TECHNIQUES.md`, `PROJECT_CATALOGUE.json` | P1-07 | `CORRECTED` | §C-018 |
| C-019 | Golly canonical source and release | `REFERENCES.md`, `LICENSE_AND_SECURITY_REVIEW.md` | P2-02 | `RETAINED` | §C-019 |
| C-020 | NetLogo license registration | `REFERENCES.md`, `FEATURE_GAP_ANALYSIS.md` | P2-06 | `QUALIFIED` | §C-020 |
| C-021 | UCA version metadata mismatch | `UCA_ENGINE_BASELINE.md`, `PROJECT_CATALOGUE.json` | P2-11 | `RETAINED` | §C-021 |
| C-022 | Paper license is not software license | `LICENSE_AND_SECURITY_REVIEW.md`, `REFERENCES.md` | P0-02 | `RETAINED` | §C-022 |
| C-023 | License snapshot MIT list | `PROJECT_CATALOGUE.json` | P0-02 | `CORRECTED` | §C-023 |
| C-024 | Security-review wording | `LICENSE_AND_SECURITY_REVIEW.md` | P2-17 | `QUALIFIED` | §C-024 |
| C-025 | CAX vs CellPyLib are separate projects | `OPEN_SOURCE_LANDSCAPE.md`, `PROJECT_COMPARISON.md` | P2-08 | `RETAINED` | §C-025 |
| C-026 | 3D centered/pattern limitations | `UCA_ENGINE_BASELINE.md`, `PROJECT_CATALOGUE.json` | P1-10 | `RETAINED` | §C-026 |
| C-027 | License is a gate, not a score component | `PROJECT_COMPARISON.md` | P0-05 | `RETAINED` | §C-027 |
| C-028 | `SOURCE_INSPECTED` status overstates currency | `PROJECT_CATALOGUE.json` | P3-02 | `CORRECTED` | §C-028 |
| C-029 | Git baseline is uncommitted | repository state | — | `RETAINED` | §C-029 |

---

## Detailed corrections

### C-001 — UCA has no declared license

| Field | Content |
|---|---|
| Original document | `LICENSE_AND_SECURITY_REVIEW.md`; `ADOPTION_ROADMAP.md`; `RESEARCH_SUMMARY.md` |
| Original claim | UCA has no license file, but the dossier recommended Apache-2.0 or MIT and a roadmap step “select a license.” |
| Audit finding | P0-01: no license evidence; public visibility grants no reuse rights; recommendation must not become a de facto decision. |
| Independent verification | No `LICENSE`, `LICENSE.txt`, `COPYING`, or `NOTICE` at repo root. `python/pyproject.toml` has name `uca-engine`, version `1.0.0`, and no `license` field. `web/package.json` has name `universal-cellular-automata-web`, version `0.0.0`, `private: true`, and no `license` field. |
| Final correction | UCA licensing status is **Unknown / no license found**. No license is selected, added, or changed. A maintainer decision is required before distribution or external reuse. Neutral options are described without recommendation. |
| Evidence references | Repository root; `python/pyproject.toml`; `web/package.json`; `LICENSE_AND_SECURITY_REVIEW.md`; ADR-016; `FINAL_RESEARCH_AUDIT.md` §7. |
| Status | `QUALIFIED` — recommendation withdrawn, fact retained. |

### C-002 — FlowLenia canonical repository and license

| Field | Content |
|---|---|
| Original document | `LICENSE_AND_SECURITY_REVIEW.md:52`; `REFERENCES.md` §2.8 and license table; `ARCHITECTURE_DEEP_DIVE.md:84`; `FEATURE_GAP_ANALYSIS.md:219`; `RESEARCH_SUMMARY.md`; `PROJECT_CATALOGUE.json` |
| Original claim | Canonical `https://github.com/maxencefaldor/FlowLenia`; **MIT**; `LICENSE`; permissive. Other files used `erwanplantec/FlowLenia` and also said MIT. |
| Audit finding | P0-02: canonical URL conflict and unsupported MIT claim. |
| Independent verification | `maxencefaldor/FlowLenia` returns **404**. `erwanplantec/FlowLenia` exists, is not archived, default branch `main`, pushed 2026-10-09. GitHub API `license` is `null`; `/license` returns 404; raw `LICENSE`, `LICENSE.md`, `LICENSE.txt`, and `COPYING` all return 404; `README.md` contains no license grant. |
| Final correction | Canonical repository is `https://github.com/erwanplantec/FlowLenia`. License status is **`NO_LICENSE_FOUND` / `UNKNOWN`**, not MIT and not permissive. Research reading only; **do not copy source**. The arXiv paper does not grant software rights. |
| Evidence references | GitHub API and raw-file checks, 2026-12-03; `REFERENCES.md` §2.8; `PROJECT_CATALOGUE.json` FlowLenia entry. |
| Status | `CORRECTED`. |

### C-003 — GPU-Cellular-Automata canonical repository and license

| Field | Content |
|---|---|
| Original document | `LICENSE_AND_SECURITY_REVIEW.md:66`; `REFERENCES.md` §4.1 and license table; `PERFORMANCE_TECHNIQUES.md:237`; `PROJECT_CATALOGUE.json` |
| Original claim | `https://github.com/bryanoliveira/GPU-Cellular-Automata` (and elsewhere `kyriakosskordilis/GPU-Cellular-Automata`), GPL-3.0, C++ CUDA + OpenMP + OpenGL, with `ca_cuda/`, `measurements/`, `tests/`, `examples/`. |
| Audit finding | P0-03: canonical URL and license conflict; repository identity confusion. |
| Independent verification | Both `bryanoliveira/GPU-Cellular-Automata` and `kyriakosskordilis/GPU-Cellular-Automata` return **404**. Canonical repository is `https://github.com/dcagigas/GPU-Cellular-Automata`: exists, not archived, default `main`, language Cuda, GPL-3.0 `LICENSE`, pushed 2025-03-03, 10 stars. Tree: `Cyclic Cellular Automaton`, `Forest Fire`, `Game of Life`, `Wire World`, `LICENSE`, `README.md`; no `ca_cuda`, `measurements`, `tests`, or `examples`. README cites Cagigas-Muñiz et al., *Efficient simulation execution of cellular automata on GPU*, Simulation Modelling Practice and Theory 118 (2022), DOI `10.1016/j.simpat.2022.102519`, and describes Look-Up Table, AN5D temporal blocking, and packet coding. `bryanoliveira/cellular-automata` is a separate MIT repository. |
| Final correction | Canonical `dcagigas/GPU-Cellular-Automata`, GPL-3.0, CUDA. Treat as a copyleft research reference; no source reuse without review. Remove the nonexistent tree claims. |
| Evidence references | GitHub API and tree, 2026-12-03; repository `README.md`; `REFERENCES.md` §4.1. |
| Status | `CORRECTED`. |

### C-004 — `casim` is not a minimal Rust engine

| Field | Content |
|---|---|
| Original document | `PROJECT_COMPARISON.md:52,77`; `LICENSE_AND_SECURITY_REVIEW.md:61`; `PROJECT_CATALOGUE.json` |
| Original claim | “Minimal Rust CA engine; double buffering”; “no PRNG”; canonical identity not independently verified. |
| Audit finding | P1-01: wrong language, stack, and architecture. |
| Independent verification | `JuniMay/casim` exists, MIT, language C++, pushed 2022-12-20. Languages: C++ 68,650, Lua 7,855, QMake 2,879, GLSL 1,356. Tree includes `casim.pro`, `opengl`, `patterns`, `scripts`, `src`, `third_party`, and a course report PDF. README describes a Qt + OpenGL 3D cellular-automata simulator with Lua-defined rules, `qmake && make`, and dependencies `xtensor`, `xlt`, `lua`, `freeglut`; third-party licenses live under `third_party/`. |
| Final correction | `casim` is a C++/Qt/OpenGL/Lua 3D CA simulator, not a minimal Rust engine. MIT applies to the root license; bundled `third_party/` was not reviewed. The original score of 55 is retained only as `ORIGINAL_CLAIM` and was built on incorrect facts. |
| Evidence references | GitHub API, tree, and README, 2026-12-03; `PROJECT_COMPARISON.md` scoring-correction block. |
| Status | `CORRECTED`. |

### C-005 — HexLife canonical repository is not found

| Field | Content |
|---|---|
| Original document | `REFERENCES.md:681`; `PERFORMANCE_TECHNIQUES.md:140`; `LICENSE_AND_SECURITY_REVIEW.md` no-license table |
| Original claim | `chirs/hexlife` / `a-statefull/HexLife`, MIT, worker transfer/recycling patterns, no commits since 2023-10-04. |
| Audit finding | P2-05: both candidate repositories are dead links. |
| Independent verification | `chirs/hexlife` and `a-statefull/HexLife` both return **404** (2026-12-03). No canonical HexLife repository or license could be verified. |
| Final correction | HexLife canonical status is **`NOT_FOUND`**. The worker transfer/recycling description cannot be attributed to a current canonical source and must not be cited as project evidence. |
| Evidence references | GitHub API checks, 2026-12-03; `REFERENCES.md`; `PERFORMANCE_TECHNIQUES.md` worker section. |
| Status | `CORRECTED`. |

### C-006 — Project scores conflict with breakdowns and rank

| Field | Content |
|---|---|
| Original document | `PROJECT_COMPARISON.md`; `PROJECT_CATALOGUE.json` |
| Original claim | Integer scores and a rank order presented as an evidence-based comparison. |
| Audit finding | P0-05: table totals conflict with detailed breakdowns; rank order conflicts with totals; `casim` and GPU-CA scores rest on wrong facts. |
| Independent verification | Arithmetic comparison of the table and breakdowns in `PROJECT_COMPARISON.md`. Confirmed conflicts: TesseraGrid 70 vs 62; Vivarium 78 vs 67; GOLDE 80 vs 72; GollyGang/ready 72 vs 68; CellularAutomata.jl 69 vs 66; sandspiel 60 vs 58; FLAMEGPU2 80 vs 72. Displayed rank also places higher totals below lower totals. |
| Final correction | Scores are retained as **`ORIGINAL_CLAIM`**, not validated measurements. A scoring-correction block was added to `PROJECT_COMPARISON.md`. No silent recomputation was performed. A methodology revision is a P0 roadmap item. |
| Evidence references | `PROJECT_COMPARISON.md` table and breakdowns; `RESEARCH_QUALITY_AUDIT.md` §5; `FINAL_ROADMAP.md` P0-04. |
| Status | `QUALIFIED`. |

### C-007 — PRNG reset semantics

| Field | Content |
|---|---|
| Original document | `UCA_ENGINE_BASELINE.md:81`; `OPEN_SOURCE_LANDSCAPE.md:61`; `RESEARCH_SUMMARY.md` |
| Original claim | “`clear` does not reset RNG; `randomize` resets.” |
| Audit finding | P0-04: the `randomize` half is wrong. |
| Independent verification | Python `Simulation.__init__` creates `Mulberry32(seed)` once. `reset()` returns `initialize()`. `clear()` zeroes the grid and history without touching the RNG. `randomize(density)` calls `initialize({"type":"random","density":density})`, which **consumes** RNG draws and does not reseed. `step_back()` pops history without restoring RNG. TS mirrors this: constructor creates the RNG; `reset()` reinitializes; `clear()` replaces the grid and clears history; `randomize()` reinitializes with a random draw; `stepBack()` does not restore RNG. |
| Final correction | `randomize` consumes draws from the current PRNG stream and does **not** reset it. `reset` reinitializes and does not reset the PRNG. `clear` and `step_back` do not reset it either. No operation currently provides PRNG-state restoration. |
| Evidence references | `python/uca_engine/core/simulation.py`; `web/src/simulation/simulation.ts`; `docs/SEMANTICS.md`; `UCA_ENGINE_BASELINE.md` PRNG section. |
| Status | `CORRECTED`. |

### C-008 — `dtype`, not `cellType`; top-level `background`

| Field | Content |
|---|---|
| Original document | `UCA_ENGINE_BASELINE.md:20,89`; `FEATURE_GAP_ANALYSIS.md:26,36` |
| Original claim | Model field `cellType`; Python reads `boundary.background`; schema lacks `boundary.background`. |
| Audit finding | P1-05: wrong property names and wrong location. |
| Independent verification | `shared/schemas/model.schema.json` defines `dtype` as an enum `int32`/`float32` with default `int32`, and a top-level `background` number with default 0. There is no `cellType` or `cell_type`. `boundary` is a string enum. `python/uca_engine/core/spec.py` reads `model.get("dtype","int32")` and `model.get("background",0)`. |
| Final correction | Use `dtype` for the numeric cell type and top-level `background` for the dead-boundary value. `boundary` is a string. All earlier `cellType`/`boundary.background` statements are superseded. |
| Evidence references | `shared/schemas/model.schema.json`; `python/uca_engine/core/spec.py`; `UCA_ENGINE_BASELINE.md` model-contract section. |
| Status | `CORRECTED`. |

### C-009 — Expression bindings `n`, `t`, `g`, `r()`

| Field | Content |
|---|---|
| Original document | `UCA_ENGINE_BASELINE.md:62`; `OPEN_SOURCE_LANDSCAPE.md:56`; `FEATURE_GAP_ANALYSIS.md` expression row |
| Original claim | Variables `s,n,t,x,y,z,g,r,pi,e`; `n` is live count for discrete and sum for continuous; `t` is generation; `g` is global population; `r` is a random variable. |
| Audit finding | P1-06: multiple semantic errors. |
| Independent verification | `docs/SEMANTICS.md` §5.11 and both engines define: `s` own state; `n` number of neighbours equal to 1; `t` sum of neighbour states; `x` last axis; `y` preceding axis (0 in 1D); `z` first axis (0 unless 3D); `g` generation index; `r()` a uniform `[0,1)` PRNG function; `pi` and `e` constants. Python `rules/__init__.py` sets `n=accumulate_counts(...,[1])` and `t=neighbour_sum`; the scalar path uses `sum(1 for v in nbrs if v == 1)` and `sum(nbrs)`. TS `rules.ts` uses `nCount` and `tSum`. Python `expression.py` `_ALLOWED_VARS` is `{s,n,t,x,y,z,g}`; `r` is not a variable. |
| Final correction | `n` = count of neighbours equal to 1 in both discrete and continuous paths; `t` = neighbour sum; `g` = generation; `r()` = PRNG function. `pi`/`e` are constants, not variables. |
| Evidence references | `docs/SEMANTICS.md` §5.11; `python/uca_engine/rules/__init__.py`; `python/uca_engine/rules/expression.py`; `web/src/simulation/rules.ts`; `web/src/simulation/expression.ts`. |
| Status | `CORRECTED`. |

### C-010 — Schema strictness was overstated

| Field | Content |
|---|---|
| Original document | `LICENSE_AND_SECURITY_REVIEW.md` security table; `UCA_ENGINE_BASELINE.md` model contract; `FEATURE_GAP_ANALYSIS.md` model row |
| Original claim | “Strict additional-property checks in schema”; unknown extra keys rejected by JSON Schema. |
| Audit finding | P1-07: partial `additionalProperties` coverage and no full runtime JSON Schema evaluation. |
| Independent verification | `shared/schemas/model.schema.json` sets `additionalProperties:false` at the top level and in `neighborhood` only. It does not set it under `rule`, `initialization`, or `defaultSize`. `rule.type` is any string at the schema layer. `python/uca_engine/core/spec.py` performs hand-written validation and does not run a full JSON Schema engine. |
| Final correction | Describe validation as “strict cross-field validation with partial `additionalProperties` coverage,” not as full JSON Schema strictness. Unknown keys are rejected where `additionalProperties:false` applies, not universally. |
| Evidence references | `shared/schemas/model.schema.json`; `python/uca_engine/core/spec.py`; `web/src/simulation/spec.ts`. |
| Status | `CORRECTED`. |

### C-011 — History limit is a default, not a hard cap

| Field | Content |
|---|---|
| Original document | `UCA_ENGINE_BASELINE.md:36,101,119`; `PERFORMANCE_TECHNIQUES.md:25,214`; `RESEARCH_SUMMARY.md:121`; `PROJECT_CATALOGUE.json` |
| Original claim | “64-frame history,” “capped at 64,” “TypeScript cap 64 frames,” memory `64*cells*4`. |
| Audit finding | P1-05: the default was described as a hard cap. |
| Independent verification | Python `Simulation.__init__(..., history_limit: int = 64)` stores the value and `_push_history` pops the oldest entry when `len > history_limit`; `history_limit <= 0` disables history. TS `historyLimit = options.historyLimit ?? 64` and `pushHistory` trims to that value. Neither source imposes an absolute 64-entry ceiling. |
| Final correction | `history_limit` defaults to 64 and is configurable; there is no source hard cap. Memory scales with the configured limit. |
| Evidence references | `python/uca_engine/core/simulation.py`; `web/src/simulation/simulation.ts`; `PROJECT_CATALOGUE.json` caveats. |
| Status | `CORRECTED`. |

### C-012 — Snapshot, checkpoint, and replay were conflated

| Field | Content |
|---|---|
| Original document | `UCA_ENGINE_BASELINE.md` history/serialization rows; `PERFORMANCE_TECHNIQUES.md` history section |
| Original claim | “Checkpointing” and “time travel” language around `to_dict`/`from_dict` and history. |
| Audit finding | P1-11: current serialization is a model + grid snapshot, not a full checkpoint. |
| Independent verification | `to_dict`/`toDict` serialize model, grid, generation, and statistics. They do not serialize history, RNG state, seed provenance, or a replay log. Python `from_dict` initializes a simulation and then overwrites grid/generation; TS applies defaults for missing fields. `step_back` restores grid and generation only. |
| Final correction | Distinguish: (a) grid snapshot; (b) full checkpoint (grid + RNG + history + seed + engine version + order); (c) deterministic replay (seed + inputs + rule + version); (d) undo/redo. UCA currently implements snapshot + bounded step-back only. No full checkpoint or replay format exists. |
| Evidence references | `python/uca_engine/core/simulation.py`; `web/src/simulation/simulation.ts`; ADR-014. |
| Status | `QUALIFIED`. |

### C-013 — Python/TS parity scope

| Field | Content |
|---|---|
| Original document | `RESEARCH_SUMMARY.md`; `PROJECT_COMPARISON.md`; `UCA_ENGINE_BASELINE.md` determinism row |
| Original claim | “Fully equivalent,” “identical,” or unqualified “same evolution” across engines. |
| Audit finding | P1-08, P1-09: parity is verified for synchronous fixtures, tolerance-based for float32, and incomplete for sequential/random and continuous boundaries. |
| Independent verification | `scripts/verify.sh` (last recorded run 2026-12-01) regenerates fixtures byte-identically and runs 201 Python + 93 web tests. Fixtures compare synchronous int32 exactly and float32 at `1e-6`. Sequential/random are compared only within the same mode. Python sequential/random mutate a padded array; TS re-resolves boundaries against a work array. Continuous Python pads exact background values while TS skips out-of-bounds neighbours. No full-matrix parity suite exists for every rule × boundary × update × dimension combination. |
| Final correction | State parity as: exact for synchronous int32 fixtures; tolerance-based for float32; same-mode only for sequential/random; continuous boundary parity not guaranteed; 3D pattern/centered behavior incompletely pinned. Do not use “fully equivalent.” |
| Evidence references | `scripts/verify.sh`; `scripts/gen_fixtures.py`; `shared/fixtures/`; `python/tests/`; `web/tests/`; `UCA_ENGINE_BASELINE.md` caveats. |
| Status | `QUALIFIED`. |

### C-014 — CAX source paths

| Field | Content |
|---|---|
| Original document | `PROJECT_CATALOGUE.json`; `REFERENCES.md` |
| Original claim | `src/cax/core/perceive.py`, `src/cax/core/update.py`, `src/cax/nn/dynamics.py`, `src/cax/systems/...`. |
| Audit finding | P1-02: stale paths; no `src/cax/systems`. |
| Independent verification | Current tree: `src/cax/core/cs.py`, `src/cax/core/perceive/`, `src/cax/core/update/`, `src/cax/cs/` (lenia, flow_lenia, particle_lenia, particle_life, boids, elementary, langton_ant, life, ...), `src/cax/nn/`, `src/cax/utils/render.py`. |
| Final correction | Replace stale paths with the current tree. Source inspection must name a commit for reproducibility. |
| Evidence references | GitHub tree, 2026-12-03; `PROJECT_CATALOGUE.json` CAX entry. |
| Status | `CORRECTED`. |

### C-015 — DynamicGrids.jl source paths

| Field | Content |
|---|---|
| Original document | `PROJECT_CATALOGUE.json` |
| Original claim | `src/core.jl`, `src/grids.jl`, `src/processors.jl`, `src/neighborhoods.jl`, `src/rng.jl`, `src/sparse.jl`, `src/generator.jl`, `src/adaptive.jl`, `src/wrappers.jl`. |
| Audit finding | P1-03: several cited files do not exist. |
| Independent verification | Current `src/`: `DynamicGrids.jl`, `adapt.jl`, `atomic.jl`, `boundaries.jl`, `copyto.jl`, `extent.jl`, `flags.jl`, `framework.jl`, `generated.jl`, `gpu.jl`, `grid.jl`, `interface.jl`, `life.jl`, `maprules.jl`, `modifyrule.jl`, `outputs/`, `parametersources.jl`, `rules.jl`, `rulesets.jl`, `sequencerules.jl`, `settings.jl`, `show.jl`, `simulationdata.jl`, `sparseopt.jl`, `utils.jl`, `wrappers/`. |
| Final correction | Replace the stale path list; keep architecture conclusions only where they map to current files. |
| Evidence references | GitHub tree, 2026-12-03; `PROJECT_CATALOGUE.json` DynamicGrids entry. |
| Status | `CORRECTED`. |

### C-016 — CellPyLib source paths

| Field | Content |
|---|---|
| Original document | `PROJECT_CATALOGUE.json` |
| Original claim | `cellpylib/rules.py`, `cellpylib/nks_rule.py`, `cellpylib/evolving_ca.py`. |
| Audit finding | P1-04: these files do not exist in the current tree. |
| Independent verification | Current `cellpylib/`: `__init__.py`, `apen.py`, `bien.py`, `ca_functions.py`, `ca_functions2d.py`, `ctrbl_rule.py`, `entropy.py`, `evoloop.py`, `hopfield_net.py`, `langtons_loop.py`, `rule_tables.py`, `sandpile.py`, `sdsr_loop.py`. `BaseRule`, `NKSRule`, `BinaryRule`, `TotalisticRule`, `ReversibleRule`, and `AsynchronousRule` are defined in `ca_functions.py`. |
| Final correction | Replace stale paths; keep the class-level features but associate them with `ca_functions.py`. |
| Evidence references | GitHub tree and raw `ca_functions.py`, 2026-12-03; `PROJECT_CATALOGUE.json` CellPyLib entry. |
| Status | `CORRECTED`. |

### C-017 — CAX “independent ~8×” performance claim

| Field | Content |
|---|---|
| Original document | `PERFORMANCE_TECHNIQUES.md:240`; `PROJECT_CATALOGUE.json` |
| Original claim | An independent February 2025 CPU/GPU Life/Lenia/Forest Fire benchmark showed about 8× GPU speedup at the largest size. |
| Audit finding | P1-12: no cited URL, artifact, or methodology. |
| Independent verification | No source link or reproducible benchmark could be located in the dossier. The project's own “up to 2000×” claim is separately `PROJECT_REPORTED`. Neither was re-run. |
| Final correction | The ~8× result is `UNVERIFIED` and must not be used as evidence. Only the project's own claim remains, labeled `PROJECT_REPORTED`. |
| Evidence references | `PERFORMANCE_TECHNIQUES.md`; `PROJECT_CATALOGUE.json` performance section. |
| Status | `QUALIFIED`. |

### C-018 — Non-finite JSON is not rejected

| Field | Content |
|---|---|
| Original document | `PERFORMANCE_TECHNIQUES.md:106`; `PROJECT_CATALOGUE.json` |
| Original claim | “Non-finite JSON values rejected in strict validation.” |
| Audit finding | P1-07: false for the Python path. |
| Independent verification | Python's `json.loads` accepts `NaN`, `Infinity`, and `-Infinity` by default. `spec.py` does not run a full JSON Schema validator, so non-finite values are not reliably rejected at parse time. |
| Final correction | Do not claim rejection. Document that non-finite JSON may be accepted and that numeric constraints are partial. |
| Evidence references | Python standard-library behavior; `python/uca_engine/core/spec.py`. |
| Status | `CORRECTED`. |

### C-019 — Golly canonical source and release

| Field | Content |
|---|---|
| Original document | `REFERENCES.md`; `LICENSE_AND_SECURITY_REVIEW.md` |
| Original claim | Canonical SourceForge project; `golly-5.1` release; GPL-2.0-or-later. |
| Audit finding | P2-02: GitHub guesses are not canonical; release evidence needs a dated source. |
| Independent verification | `GollyGang/golly` returns 404. Canonical project is `https://sourceforge.net/projects/golly/`. SourceForge RSS is current; release files are dated 2026-11-15 04:03 UTC. `golly-5.1` naming was not re-extracted in this pass; the earlier claim is retained with that limitation. |
| Final correction | Keep SourceForge as canonical; do not cite a GitHub mirror. Record the release date as the file date, not as an independently reproduced build. |
| Evidence references | SourceForge project and RSS, 2026-12-03; `REFERENCES.md` Golly entry. |
| Status | `RETAINED` with dated evidence. |

### C-020 — NetLogo license registration

| Field | Content |
|---|---|
| Original document | `REFERENCES.md`; `FEATURE_GAP_ANALYSIS.md` |
| Original claim | NetLogo is GPL-2.0 but absent from the license table; agent-based, not a dense CA engine. |
| Audit finding | P2-06: license/source-register incompleteness. |
| Independent verification | `NetLogo/NetLogo` exists, is not archived, language Scala, pushed 2026-12-02, and `LICENSE` is GPL-2.0. It is an agent-based modeling platform, not a UCA-contract engine. |
| Final correction | Record GPL-2.0 and the agent-based classification. Do not treat NetLogo as a direct dense-CA competitor or a source-reuse candidate. |
| Evidence references | GitHub API and `LICENSE`, 2026-12-03; `REFERENCES.md`. |
| Status | `QUALIFIED`. |

### C-021 — UCA version metadata mismatch

| Field | Content |
|---|---|
| Original document | `UCA_ENGINE_BASELINE.md`; `PROJECT_CATALOGUE.json` |
| Original claim | Version labels presented without reconciliation. |
| Audit finding | P2-11: four different version labels. |
| Independent verification | `python/pyproject.toml` version `1.0.0`; `CHANGELOG.md` latest `v0.1.0`; `docs/SEMANTICS.md` version `1.0`; `web/package.json` version `0.0.0` and `private: true`. |
| Final correction | Document the mismatch explicitly. It is a release-label inconsistency, not evidence of a functional defect. No version was changed. |
| Evidence references | `python/pyproject.toml`; `CHANGELOG.md`; `docs/SEMANTICS.md`; `web/package.json`; `PROJECT_CATALOGUE.json` caveats. |
| Status | `RETAINED` as a documented inconsistency. |

### C-022 — A paper license is not a software license

| Field | Content |
|---|---|
| Original document | `LICENSE_AND_SECURITY_REVIEW.md`; `REFERENCES.md` |
| Original claim | FlowLenia license inference from its publication/association. |
| Audit finding | P0-02: category error. |
| Independent verification | The FlowLenia paper is arXiv:2212.07906. No repository license file or README grant exists. Publication terms govern the paper, not the source repository. |
| Final correction | Do not infer a software license from a paper. FlowLenia code remains `NO_LICENSE_FOUND`. |
| Evidence references | arXiv:2212.07906; `erwanplantec/FlowLenia` repository checks, 2026-12-03. |
| Status | `RETAINED` as a rule. |

### C-023 — License snapshot MIT list

| Field | Content |
|---|---|
| Original document | `PROJECT_CATALOGUE.json` |
| Original claim | FlowLenia listed under MIT in `license_snapshot`. |
| Audit finding | P0-02. |
| Independent verification | Same evidence as C-002: no license found. |
| Final correction | Removed FlowLenia from the MIT list and added it to `NO_LICENSE_FOUND`. |
| Evidence references | `PROJECT_CATALOGUE.json` license snapshot. |
| Status | `CORRECTED`. |

### C-024 — Security-review wording

| Field | Content |
|---|---|
| Original document | `LICENSE_AND_SECURITY_REVIEW.md` |
| Original claim | “Strict additional-property checks”; “non-finite rejected”; “all malformed inputs fuzzed” implied completeness. |
| Audit finding | P2-17: overstatement of validation and fuzzing coverage. |
| Independent verification | Partial `additionalProperties` coverage; no full JSON Schema runtime; no fuzz suite found. |
| Final correction | Qualify the claims and state what was not verified. No security guarantee is implied. |
| Evidence references | `LICENSE_AND_SECURITY_REVIEW.md` security section; `shared/schemas/model.schema.json`; `python/uca_engine/core/spec.py`. |
| Status | `QUALIFIED`. |

### C-025 — CAX and CellPyLib are separate projects

| Field | Content |
|---|---|
| Original document | `OPEN_SOURCE_LANDSCAPE.md`; `PROJECT_COMPARISON.md` |
| Original claim | Section title “CellPyLib JAX CAX” could imply lineage. |
| Audit finding | P2-08: separate authors, licenses, and architectures. |
| Independent verification | CellPyLib: `lantunes/cellpylib`, Apache-2.0, pure NumPy. CAX: `maxencefaldor/cax`, MIT, JAX/Flax. No shared lineage or code ownership was found. |
| Final correction | Keep them as distinct projects; do not merge source, maintenance, APIs, or benchmarks. |
| Evidence references | GitHub API and source trees, 2026-12-03. |
| Status | `RETAINED` as a clarification. |

### C-026 — 3D centered/pattern limitations

| Field | Content |
|---|---|
| Original document | `UCA_ENGINE_BASELINE.md`; `PROJECT_CATALOGUE.json` |
| Original claim | 3D centered and pattern behavior described as implemented. |
| Audit finding | P1-10: implementation is partial and asymmetric across engines. |
| Independent verification | Python centered uses a z offset; TS centered uses x/y; pattern application is not fully 3D; TS patterns are 2D; the studio renders a 2D slice. |
| Final correction | Retain the limitation as an explicit caveat. Do not describe 3D editing or pattern support as complete. |
| Evidence references | `python/uca_engine/core/simulation.py`; `web/src/simulation/simulation.ts`; `UCA_ENGINE_BASELINE.md`; `PROJECT_CATALOGUE.json`. |
| Status | `RETAINED` as a documented limitation. |

### C-027 — License is a gate, not a score component

| Field | Content |
|---|---|
| Original document | `PROJECT_COMPARISON.md` |
| Original claim | License compatibility is separate from the 100-point score. |
| Audit finding | P0-05 context: this design choice is sound and should be preserved. |
| Independent verification | The scoring framework lists eight non-license criteria; the license gate is a separate vocabulary. |
| Final correction | Retain the separation. Do not fold license compatibility into the numeric score during any future revision. |
| Evidence references | `PROJECT_COMPARISON.md` scoring framework and license gate. |
| Status | `RETAINED`. |

### C-028 — `SOURCE_INSPECTED` overstates currency

| Field | Content |
|---|---|
| Original document | `PROJECT_CATALOGUE.json` |
| Original claim | Several entries marked `SOURCE_INSPECTED` while their license or paths were stale. |
| Audit finding | P3-02: status conflates “read at some point” with “currently verified.” |
| Independent verification | FlowLenia, casim, GPU-CA, CAX, CellPyLib, and DynamicGrids all had stale or wrong fields under `SOURCE_INSPECTED`. |
| Final correction | Use `VERIFIED` only for facts rechecked in this pass with dated evidence; keep `SOURCE_INSPECTED` for historical inspection and state its limits. |
| Evidence references | `PROJECT_CATALOGUE.json` status labels and corrected entries. |
| Status | `CORRECTED`. |

### C-029 — Git baseline remains uncommitted

| Field | Content |
|---|---|
| Original document | Repository state |
| Original claim | “No commits yet on master”; all files untracked. |
| Audit finding | No version-control baseline exists; untracked files must not be treated as disposable. |
| Independent verification | `git status --short --branch` reports `## No commits yet on master` and untracked `AGENTS.md`, `CHANGELOG.md`, `README.md`, `docs/`, `python/`, `scripts/`, `shared/`, `web/`. |
| Final correction | No staging, commit, reset, clean, branch switch, or deletion was performed. The baseline is preserved for the maintainer to commit when ready. |
| Evidence references | `git status` before and after this pass; `FINAL_RESEARCH_AUDIT.md` §9. |
| Status | `RETAINED`. |

---

## Corrections deliberately not made

- **No score recomputation.** The scoring framework and tie policy need revision first; recomputing individual numbers would create false precision and erase the evidence of the original conflict.
- **No license selection or file creation.** ADR-016 remains deferred.
- **No application source changes.** The audit found no application correctness bug requiring a code change; P0 items are research/adoption-safety issues.
- **No external code copied.** Candidate repositories were read only; no package was installed or executed.
- **No original audit conclusion silently rewritten.** Banners mark the four audit documents as historical; superseding statements live in this log and the consolidation documents.
