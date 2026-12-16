# Research quality audit — UCA open-source cellular automata dossier

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

> **Historical audit record (2026-12-01), preserved for traceability.** This document records the independent audit as performed; its conclusions are not silently rewritten. Corrections applied after this audit, ADR dispositions, and the consolidated baseline are in `CORRECTION_LOG.md`, `ADR_DECISION_REGISTER.md`, `RESEARCH_CONSOLIDATION.md`, `FINAL_RESEARCH_AUDIT.md`, and `FINAL_ROADMAP.md`. Where this document and those newer evidence-backed records differ, the newer record supersedes it.

**Audit date:** 2026-12-01  
**Audit mode:** independent, read-only research-integrity review; **not implementation**  
**Source snapshot reviewed:** all files in `docs/research/`, including every project named in `PROJECT_CATALOGUE.json`, `REFERENCES.md`, `PROJECT_COMPARISON.md`, `ARCHITECTURE_DEEP_DIVE.md`, `PERFORMANCE_TECHNIQUES.md`, `FEATURE_GAP_ANALYSIS.md`, `LICENSE_AND_SECURITY_REVIEW.md`, `ADOPTION_ROADMAP.md`, `OPEN_SOURCE_LANDSCAPE.md`, `RESEARCH_SUMMARY.md`, and `UCA_ENGINE_BASELINE.md`, plus relevant normative UCA source.  
**Outputs:** this file plus `EVIDENCE_REGISTER.md`, `TECHNIQUE_CLASSIFICATION.md`, and `ADR_PROPOSALS.md`. No existing research or application source was edited; no packages, code, scripts, licenses, or fixtures from candidates were added or executed. No `docs/adr/` records were created.

This is technical research due diligence, **not legal advice**, a security certification, a completed scientific review, or a claim that no other CA projects exist.

---

## 1. Scope and method

### 1.1 Research-integrity questions asked

The original dossier was checked against the ten requested questions. Evidence standards used here are deliberately stricter than “the project says so.”

| # | Integrity question | Result of independent review | Evidence / finding |
|---:|---|---|---|
| 1 | Are all named projects real and correctly identified? | **Mixed; corrections required.** Most key repositories and names are real. Some canonical URLs, project names, language/stack claims, source paths, and distinct projects are wrong or conflated. Non-exhaustiveness is correctly stated. | Primary checks against `gh api`, canonical source, current GitHub tree, raw `LICENSE`, package metadata, SourceForge RSS, and local UCA. Examples in Findings 3.1–3.8. `OPEN_SOURCE_LANDSCAPE.md §4`, `PROJECT_CATALOGUE.json`, `REFERENCES.md`. |
| 2 | Are canonical URLs correct? | **Not uniformly.** Correct key URLs include CellPyLib, CAX, DynamicGrids.jl, Ready, FLAMEGPU2, Lenia, js-revca, TesseraGrid, Vivarium, gpu-io, GOLDE, Sandspiel, GPU.js, dcagigas GPU-CA, NetLogo, NCAtorch, and Golly SourceForge. FlowLenia, FlowLenia alternate, HexLife, and GPU-Cellular-Automata URLs require correction/removal. | `gh api repos/...`, GitHub search, SourceForge RSS. `LICENSE_AND_SECURITY_REVIEW.md`, `REFERENCES.md`, `PROJECT_CATALOGUE.json`. |
| 3 | Are names/descriptions accurate? | **Mostly, with material exceptions.** `casim` is not a minimal Rust engine; `CAX` is not “CellPyLib JAX”; `FlowLenia` is not safely callable MIT on current evidence; `GPU-Cellular-Automata` is a different repo from `bryanoliveira/cellular-automata`; UCA app version and semantics version must not be conflated. | `README` from JuniMay/casim; current CAX tree; FlowLenia raw source; `python/pyproject.toml`, `web/package.json`, `CHANGELOG.md`, `docs/SEMANTICS.md`. |
| 4 | Are licenses verified from primary evidence? | **Not for every project; key contradictions remain.** `PROJECT_CATALOGUE.json` says `VERIFIED` in a way that overstates evidence. FlowLenia MIT conflicts with current no-license evidence; FlowLenia alternate canonical URL is 404; GPU-Cellular-Automata has three canonical/license conflicts. `NO_LICENSE_FOUND` must not be treated as `UNKNOWN`, and neither permits copying. `casim` MIT does not automatically license bundled third-party code. UCA itself has no license. | Raw `LICENSE`/`COPYING`, GitHub license endpoint, package metadata. `LICENSE_AND_SECURITY_REVIEW.md`. No licensing files were changed. |
| 5 | Are maintenance/release dates checked and dated? | **Partly.** Snapshot `2026-12-01` is consistent. Mutable fields are not uniformly complete; several scores inherit stale fields; one release claim incorrectly folds source posting with release date; one external benchmark has no citation. Some facts say `Not verified`. Original source paths are not uniformly rechecked. | `gh api .pushed_at`, `.updated_at`, `.archived`, GitHub releases/source, SourceForge RSS. `PROJECT_COMPARISON.md`, `REFERENCES.md`. |
| 6 | Is source inspection supported? | **Partly, with stale references.** Strong for UCA and top projects; shallower for long-tail projects; explicitly admitted. But `REFERENCES.md` and `PROJECT_CATALOGUE.json` contain nonexistent/stale source paths and nonexistent repositories. `SOURCE_INSPECTED` must not imply current `main` inspection or complete source review. | `PROJECT_CATALOGUE.json source_paths`, `REFERENCES.md`, current GitHub trees, UCA source. `OPEN_SOURCE_LANDSCAPE.md §3.4`. |
| 7 | Are architecture claims supported? | **Mostly, with overstatements and precision errors.** Strong local UCA source reading. Cross-language scope is honestly limited for `sequential`/`random`, but not consistently in summaries. `casim`, `GPU-Cellular-Automata`, `CAX`, `Golly Ready`, `HexLife`, `CAX` NCA and GPU architecture facts need correction. `n`/`t`, PRNG reset, `dtype`, boundary/background, schema strictness, and history-cap statements need correction. | Current UCA `spec.py`, `grid.py`, `simulation.py`, `rules`, `rendering`, schema; current external source; `RESEARCH_SUMMARY.md §7`, `UCA_ENGINE_BASELINE.md`, `ARCHITECTURE_DEEP_DIVE.md`. |
| 8 | Are performance claims reproducible? | **Not independently reproducible.** UCA has a real local methodology and table but original wording sometimes calls repository-local numbers “verified” rather than “project-local”; external claims are often clearly marked but sometimes insufficiently sourced. No external benchmark was re-run; no performance claim in my audit is a new measurement. | `scripts/bench.py`, `docs/PERFORMANCE.md`, `PERFORMANCE_TECHNIQUES.md`. `CAX` independent benchmark claim lacks a URL in original source register. Project author claims are not UCA results. |
| 9 | Is scoring arithmetic/classification sound? | **No.** Scoring formula is transparent, but scores are not uniformly recomputed; table totals conflict with detailed breakdowns; ranking conflicts with table; score order conflicts with rank; external facts feed scores despite factual errors. License remains a separate gate, which is good. `casim` and `GPU-Cellular-Automata` scores are built on incorrect facts. | `PROJECT_COMPARISON.md` tables vs detailed breakdowns vs overall ranking. See Scoring audit. |
| 10 | Is evidence logic separating verified, inferred, and unknown sound? | **Mostly, but not completely.** Original has good `Unknown/Not verified`, project-claim, and evidence labels. Contradictions weaken it. `VERIFIED` is sometimes used for source reading while adjacent `Not verified` flags say nothing was checked; `GPU.js` lacks a source-path list; `FlowLenia` “MIT + source inspected” conflicts with no-license; `casim` “MIT verified” conflicts with separate canonical uncertainty; `PERFORMANCE_TECHNIQUES` calls an uncited benchmark independent. No claims are promoted solely from marketing. | `PROJECT_CATALOGUE.json status_labels`, `PROJECT_COMPARISON.md evidence labels`, `PERFORMANCE_TECHNIQUES.md evidence policy`, `LICENSE_AND_SECURITY_REVIEW.md`. |

### 1.2 Evidence hierarchy

1. **Local primary evidence:** current UCA normative docs, JSON Schema, Python/TS source, tests, `scripts/verify.sh`, generated fixtures, package metadata; current external source read read-only.
2. **Project-author claim:** README/docs/benchmark assertions; not independently reproduced.
3. **Third-party independent report:** only when an actual source is identified; not automatically reproduced locally.
4. **Inference:** engineering assessment linked to evidence.
5. **Unknown / Not verified:** insufficient source, unavailable primary evidence, no independent test, or failed current recheck.
6. **Not found:** attempted canonical path/repo/license not found; not equivalent to a legal conclusion.

**No source-copy recommendation is safe without a separate license review.** Reimplementing a documented technique is not copying source, but it still requires care about patent/provenance, scientific attribution, and generated data.

### 1.3 Phases performed

- **Phase 1:** read full original corpus; checked project names, source, source paths, canonical URLs, dates, architecture, performance, scoring, classifications, evidence logic, references, duplicates, and contradictions; listed negative findings.
- **Phase 2:** contradiction/severity analysis below; no original file edited.
- **Phase 3:** current-primary-source rechecks for UCA and key mutable projects/licenses; no candidate installation or execution.
- **Phase 4:** recommendations only; no implementation, semantic changes, PRNG changes, license changes, or app source modifications.
- **Phase 5:** technical ideas classified in `TECHNIQUE_CLASSIFICATION.md`.
- **Phase 6:** proposed ADRs in `ADR_PROPOSALS.md`.
- **Phase 7:** P0–P3 recommendations in §7.

### 1.4 UCA local verification retained

The original `scripts/verify.sh` result is **not my independent re-run of candidate projects**, but it is local evidence in the original corpus:

```text
scripts/verify.sh -> PASS all gates green; passed: 7 failed: 0
Python pytest -> 201 passed
shared models -> valid
patterns -> 9 ok
fixtures -> byte-identical after regeneration
TypeScript -> typecheck passed
Vitest -> 93 passed / 11 files
Vite -> production build passed
```

Host in original run: Linux WSL2 x86_64, Node `v24.21.0`, Python `3.14.4`. UCA package `uca-engine` `1.0.0`, normative `docs/SEMANTICS.md` `v1.0`, changelog `v0.1.0`, web private version `0.0.0`. These version numbers are different facts, not interchangeable. `python`, `pip`, `uv`, ARM64, browser-on-real-device coverage, CI, performance, and security are not established by that green test run.

---

## 2. Research-integrity scorecard

Scores below are **audit judgments**, not project-quality scores. `5` = strong evidence/discipline; `4` = good with noted gaps; `3` = mixed; `2` = material problems; `1` = unreliable without correction. They do not replace `PROJECT_COMPARISON` weights.

| Area | Score | Assessment |
|---|---:|---|
| **Overall research discipline** | **3/5** | Strong scope, primary-source preference, explicit unknowns, no candidate execution, no fabricated benchmarks; undermined by concrete contradictions and stale source/license facts. |
| UCA baseline fidelity | **4/5** | Strong local source reading and honest parity caveats; several inaccurate summaries (`randomize`, `dtype`, `n/t`, boundary, schema, history) and version confusion. |
| Project identity / canonical naming | **3/5** | Most key projects correct; several canonical URL and stack errors; non-exhaustive catalogue is acknowledged. |
| Source inspection quality | **3/5** | Good top-project depth and explicit shallowness for tail; stale source paths and inconsistent `SOURCE_INSPECTED`. |
| License accuracy | **3/5** | Strong license gate and UCA no-license finding; current FlowLenia and GPU-Cellular-Automata conflicts; no legal review; `casim` third-party licenses not fully reviewed. |
| Maintenance / release freshness | **3/5** | Clear snapshot and many mutable checks; incomplete release/activity coverage and stale paths. |
| Performance evidence discipline | **4/5** | Excellent UCA methodology and project-author labeling; one uncited independent claim and inconsistent history-cap/cross-language claims; no external re-run. |
| Scoring arithmetic / ranking | **2/5** | Weights are clear but totals and ordering are inconsistent; inaccurate facts feed scores. |
| Evidence classification | **3/5** | Good vocabulary; overused `VERIFIED`, `SOURCE_INSPECTED`, `MIT`, `proven`; contradictions remain. |
| Cross-reference / duplicate control | **3/5** | Many useful cross-links; duplicate `GOLDE`, case duplicate `Sandspiel`, conflicting URLs and inconsistent source registers; aliases not explicit everywhere. |
| Final roadmap quality | **4/5** | Sensible correctness-first order, parity tests, licensing, CI, optional backends; undermined by recommending adoption of incorrectly verified projects and by lack of measured acceptance data. |

**Verdict:** `AUDITED_WITH_CORRECTIONS_REQUIRED`. The original research is useful and candid, but **not clean enough to use as an adoption or legal basis without applying corrections in this audit**. No application correctness failure is inferred merely because research prose is inaccurate.

---

## 3. Findings by severity

### Severity model

- **P0 — blocks trusted reuse:** can mislead license/compatibility, canonical-source selection, semantic reproducibility, or safety; must be corrected before adoption. P0 here does **not** assert UCA `synchronous` outputs are wrong; green tests and known scoped claims still stand.
- **P1 — high research/engineering risk:** material factual contradiction, unsupported score, missing evidence, parity gap, or validation limitation; correct before relying on affected claims.
- **P2 — medium quality issue:** stale source path, terminology/version ambiguity, duplicate, incomplete metadata, minor scoring inconsistency; correct during next research pass.
- **P3 — low-quality/nice-to-have:** editorial clarity, unknowns to disclose, optional stronger verification; no effect on key conclusions.

### 3.1 P0 findings

#### P0-01 — UCA has no established license; no source reuse may be inferred

`LICENSE_AND_SECURITY_REVIEW.md` correctly finds no root `LICENSE`, `COPYING`, `NOTICE`, `pyproject` license, or web `license`, and no git history. Yet `ADOPTION_ROADMAP.md` recommends adding a license, `PROJECT_COMPARISON.md` treats projects as “potentially compatible subject to legal review,” and `RESEARCH_SUMMARY` groups UCA separately. **No current UCA reuse/distribution terms exist.** Do not call UCA “open source” or copy its code/data based on this dossier. `ADR-016` leaves this decision to explicit maintainer approval; **no license was selected or changed here.**

#### P0-02 — FlowLenia license/canonical-source conflict is unsafe

Original `LICENSE_AND_SECURITY_REVIEW.md` says canonical `https://github.com/maxencefaldor/FlowLenia`, **MIT**, with `LICENSE`. `REFERENCES.md`, `RESEARCH_SUMMARY.md`, and `PROJECT_CATALOGUE.json` instead use `https://github.com/erwanplantec/FlowLenia`. Current primary checks:

- `https://github.com/maxencefaldor/FlowLenia` → **404**;
- `https://github.com/erwanplantec/FlowLenia` → current canonical `erwanplantec/FlowLenia`, not archived;
- `gh api repos/erwanplantec/FlowLenia --jq .license` → `null`;
- `repos/erwanplantec/FlowLenia/license` → **404**;
- raw `main/LICENSE`, `main/LICENSE.md`, `main/LICENSE.txt` attempts → **404**;
- current `README.md` has no license grant.

Canonical source is `erwanplantec/FlowLenia`, but **MIT must not be relied on; current license status is `NO_LICENSE_FOUND` / `UNKNOWN`, not permissive**. Original source-path claims such as `flowlenia/`, `FlowLenia.ipynb`, `examples/`, and `scripts/` cannot establish current license or compatibility. No FlowLenia adoption/copy is safe without a new primary check and written permission if needed. Scientific FlowLenia papers do not grant code rights.

#### P0-03 — GPU-Cellular-Automata has canonical-URL and license conflicts

Original references conflict:

- `https://github.com/bryanoliveira/GPU-Cellular-Automata` in `REFERENCES.md` and `PROJECT_CATALOGUE.json`;
- `https://github.com/kyriakosskordilis/GPU-Cellular-Automata` in `LICENSE_AND_SECURITY_REVIEW.md`;
- `https://github.com/bryanoliveira/GPU-Cellular-Automata` vs `bryanoliveira/cellular-automata`, a **different** MIT project in `PERFORMANCE_TECHNIQUES.md` and `PROJECT_COMPARISON.md`.

Current primary checks show the first two return **404**. GitHub repository search identifies **`https://github.com/dcagigas/GPU-Cellular-Automata`**, GPL-3.0, with the packet-coding paper and CUDA sources. `bryanoliveira/cellular-automata` remains a separate MIT CUDA/OpenMP dense-Life project. **Do not merge scores, source paths, benchmarks, licenses, or recommendations across these projects.** Existing `GPU-Cellular-Automata` score and `ca_cuda`/`measurements` evidence cannot be trusted until rebound to `dcagigas`. No copyleft source may enter UCA without separate policy/legal review.

#### P0-04 — PRNG reproducibility claims are inaccurate in original research

`docs/SEMANTICS.md`, `python/uca_engine/core/simulation.py`, and `web/src/simulation/simulation.ts` show:

- `Mulberry32` is seeded only at `Simulation` construction;
- `reset`, `initialize`, `clear`, and `randomize` do **not** restore/reset PRNG state;
- `reset` and `randomize` can themselves consume PRNG draws;
- `randomize` resets generation/history but **not RNG**;
- `clear` resets generation/history but **not RNG**;
- `step_back` restores grid + decrements generation but **not RNG**.

Yet `UCA_ENGINE_BASELINE.md §PRNG` says “`clear` does not reset RNG; `randomize` resets,” and `OPEN_SOURCE_LANDSCAPE.md` says “`randomize` resets.” `RESEARCH_SUMMARY` separately says `step_back` does not restore RNG, so the original is internally inconsistent. **Current claims must use `randomize resets RNG: NOT VERIFIED; actual source says no`.** Any proposed replay/checkpoint feature must explicitly capture `Mulberry32` state, generation, order, model, initialization, history policy, and seed; `ADR-004` and `ADR-010` require this.

#### P0-05 — Core scoring is internally inconsistent and not safely comparable

`PROJECT_COMPARISON.md` uses clear 100-point weights but original totals do not always equal detailed breakdowns; rank does not always match score; overall ranking mixes table totals, breakdown totals, and narrative. Key conflicts include **TesseraGrid table 70 vs breakdown 62**, **Vivarium table 78 vs breakdown 67**, **GOLDE table 80 vs breakdown 72**, **Golly Ready table 72 vs breakdown 68**, **CellularAutomata.jl table 69 vs breakdown 66**, **sandspiel table 60 vs breakdown 58**, **FLAMEGPU2 table 80 vs breakdown 72**, and **CAX/casim facts contradict other sections**. `casim` score **55** is based partly on incorrect “minimal Rust” evidence. **Do not present existing rank order as empirical proof.** Recompute only after resolving facts and explicitly stating a tie policy. See Scoring audit.

### 3.2 P1 findings

#### P1-01 — `casim` identity/stack/language facts conflict

Original says **minimal Rust CA engine**, `casim`, double buffering, no PRNG; also says canonical not independently verified and source inspection limited. Current primary `JuniMay/casim` says **Cellular Automata SIMulator**, uses **C++**, Qt, OpenGL/freeglut, **Lua** for rule definitions, `qmake && make`, supports **3D CA**, has `third_party`, and self-describes assignment-quality implementation; it is not a minimal Rust engine. Canonical `JuniMay/casim` and MIT root license are verified, but **third-party bundled licenses and runtime-rule sandboxing are not**. Current `pushed_at` 2022-12-20, `updated_at` 2024-06-16, not archived; activity is not equivalent to recent maintenance. `casim` score/recommendation must be rebuilt on actual evidence.

#### P1-02 — Original CAX source register does not match current source layout

`PROJECT_COMPARISON` has `src/cax/core/` + `src/cax/cs/`, which is plausible. But `REFERENCES.md` and `PROJECT_CATALOGUE.json` cite `src/cax/core/perceive.py`, `src/cax/core/update.py`, `src/cax/nn/dynamics.py`, `src/cax/systems/...`, and `src/cax/systems/nca`; current tree has **`src/cax/core/perceive/`, `src/cax/core/update/`, `src/cax/cs/`, `src/cax/core/update/nca_update.py`**, no `src/cax/systems`. Example current systems are under `src/cax/cs/...`. `src/cax/core/cs.py`, `src/cax/utils/render.py`, `src/cax/core/perceive/`, `src/cax/core/update/`, `src/cax/cs/`, `examples`, `tests` should replace stale paths. Architecture conclusions about `ComplexSystem`, `perceive`, `update`, NCA, Lenia, FlowLenia, etc. need to be checked against those current paths; source inspection should name a commit. `CAX` MIT itself is verified.

#### P1-03 — DynamicGrids.jl source register cites stale/nonexistent paths

`REFERENCES.md` lists `src/core.jl`, `src/rng.jl`, `src/grids.jl`, `src/wrappers.jl`, `src/boundaries.jl`, `src/neighborhoods.jl`, `src/sparse.jl`, `src/generator.jl`, `src/adaptive.jl`, and `src/adaptive.jl`-style names; current `dev` tree has, for example, **`src/grid.jl`, `src/maprules.jl`, `src/modifyrule.jl`, `src/atomic.jl`, `src/gpu.jl`, `src/sparseopt.jl`, `src/wrappers/`, `src/adapt.jl`, `src/sequencerules.jl`**, no `src/core.jl`, `src/rng.jl`, `src/grids.jl`, `src/wrappers.jl`, `src/neighborhoods.jl`, `src/sparse.jl`, or `src/generator.jl`. `PROJECT_COMPARISON` uses several correct current paths in its score notes. `DynamicGrids.jl` canonical repo, raw MIT license, `NOASSERTION` API note are supported; **architecture evidence and `SOURCE_INSPECTED` should cite current commit/paths, not an assumed older layout**.

#### P1-04 — CellPyLib source register names files not in current `master`

Current `CellPyLib` tree has `cellpylib/ca_functions.py`, `ca_functions2d.py`, `ctrbl_rule.py`, `rule_tables.py`, `entropy.py`, `apen.py`, `langtons_loop.py`, `sdsr_loop.py`, `evoloop.py`, `sandpile.py`, etc.; `BaseRule`, `NKSRule`, `BinaryRule`, `TotalisticRule`, `ReversibleRule`, `AsynchronousRule` are imported from **`ca_functions`**. It does **not** currently list `cellpylib/rules.py`, `nks_rule.py`, `reversible.py`, or `asynchronous.py`. `REFERENCES.md` and `PROJECT_CATALOGUE.json` cite `cellpylib/rules.py`, `cellpylib/nks_rule.py`; `PROJECT_COMPARISON` uses `rule_tables.py`, `ca_functions.py`, `ca_functions2d.py`, `ctrbl_rule.py`, which are better. `PROJECT_CATALOGUE` also omits `ca_functions2d.py`, `entropy.py`, `rule_tables.py`, etc. `CellPyLib` canonical `lantunes/cellpylib`, Apache-2.0 `LICENSE.txt`, `2.4.0`, last `pushed_at` 2023-02-21, not archived, `PROJECT_REPORTED` dormancy are supported; **current source recheck is required before reuse**.

#### P1-05 — Feature/schema/cell-type claims conflict with UCA source

- `FEATURE_GAP_ANALYSIS.md` says `cell_type`/`dtype`, `cell_type=float32`, or “need verify actual schema key”; `UCA_ENGINE_BASELINE.md` says `cellType`. Actual schema and both engines use **`dtype`: `int32` or `float32`**. `continuous` requires synchronous; `float32` is not the `continuous` rule name.
- `UCA_ENGINE_BASELINE.md` says `cellType`; actual `shared/schemas/model.schema.json` has `dtype`. `RESEARCH_SUMMARY` known-gap wording must be corrected.
- `background` is **top-level**, default 0. `boundary` is a string, not an object. No `boundary.background` property exists. Original known-gap `Python reads boundary.background` and `Python no background schema property though it reads boundary.background` are inaccurate; source reads **`model.background`**. `PROJECT_CATALOGUE.known_parity_caveats.background_schema` conflicts with its own UCA schema summary.
- `empty` initialization uses 0 in both engines and `clear` uses 0; source does not use nonzero `background`. Normative `docs/SEMANTICS.md` says `empty` all cells `background (0)`, but nonzero `background` behavior must not be inferred from that prose. This is a source/doc discrepancy to test, not a research-only cleanup.
- `history_limit` default 64 is not necessarily a hard cap of 64 in current source; `PERFORMANCE_TECHNIQUES.md` says TypeScript cap 64, original baseline says 64-frame history. Source `historyLimit`/`history_limit` has no explicit upper clamp; Python `history_limit<=0` disables history. `ADR-010` distinguishes default, configured limit, and future checkpoint policy.

#### P1-06 — Expression-rule research is incomplete/incorrect

Current `docs/SEMANTICS.md`, Python `ExpressionRule`, TS `ExpressionRule`, and `compileExpression` establish `n` = count of neighbors equal to **1** and `t` = sum of neighbor states. Original `FEATURE_GAP_ANALYSIS.md` says `n` live count for discrete, sum for continuous; `UCA_ENGINE_BASELINE.md` repeats that. That is **not what current UCA does**. `and`, `or`, `not` are **keywords/operators**, not called functions; only `if`, `min`, `max`, `floor`, `abs`, and `r()` are called functions. `r` handling is not uniformly “allowed var” source evidence; bare `r` may work in implementation while normative says `r()`. Current implementation also exposes `pi`/`e`, which original research sometimes omits. Known scalar/parity gaps remain: NumPy vs scalar evaluation, `n`, `%`, logical behavior, rounding, nonfinite results, unknown names, `r()` draw counts, and division-by-zero are not exhaustively fixture-tested. Normative `docs/SEMANTICS.md` says expression clamps **and warns on out-of-range**; current source shows clamping without a warning. `ADR-003`, `ADR-004`, and `ADR-015` require edge tests; no semantic change is proposed here.

#### P1-07 — Schema “strict” claims are broader than runtime behavior

`shared/schemas/model.schema.json` is JSON Schema 2020-12 and top-level `additionalProperties:false`; `neighborhood` is also strict. But `rule` does **not** set `additionalProperties:false`, `initialization` does not, `defaultSize` does not, `parameters` is intentionally open, and `rule.type` is any string at schema level (13-type enforcement is engine-level). Runtime Python and TS do not simply apply the entire JSON Schema. Both preserve/ignore unknown top-level keys; model `id` pattern/length are not fully runtime-enforced; `name` runtime checks nonempty rather than max length; `background` only checks numeric type, not finite; `from_array` checks length but not state range/finite in current source. Python `json.loads` accepts `NaN`, `Infinity`, `-Infinity`, and CLI `uca validate` calls `load_model_file`, not a full JSON Schema validator. `PERFORMANCE_TECHNIQUES.md` says nonfinite JSON rejected in strict validation; `RESEARCH_SUMMARY` says strict/no silent precision; `UCA_ENGINE_BASELINE` overstates unknown-key rejection. **Separate “schema-valid JSON” from “runtime-valid model”; do not claim identical runtime strictness until tests prove it.** `ADR-001`, `ADR-003`, `ADR-014`, and P1 roadmap preserve this distinction.

#### P1-08 — Continuous boundary and Python/TS parity is not fully proven

Current source confirms `ContinuousRule` differs:

- Python pads with exact `background` for `dead`, periodic, reflective, clamp, then accumulates float64 and casts float32.
- TS reads neighbors through `readNeighbor`, **skips `null` out-of-bounds**, does not renormalize kernel weights, accumulates JS number and stores Float32.
- TS `ContinuousRule` lacks Python’s `sigma > 0` rejection.
- `docs/SEMANTICS.md` calls for boundary-aware padded neighbors and float32 `1e-6`, not blanket proof on `dead`.

Original `FEATURE_GAP_ANALYSIS` notes divergence, but summaries sometimes present cross-language `1e-6` too broadly. `ADR-003` and `ADR-012` require continuous/boundary tests; no GPU/sparse replacement may inherit this caveat silently.

#### P1-09 — Sequential/random parity claims are appropriately limited but source gaps are real

Core `synchronous` evidence is strong. `sequential`/`random` are **not** proven byte-identical Python↔TS. Current Python `_step_cellwise`:

- copies original grid to `grid`;
- creates padded array once;
- updates a cell in `padded` central location;
- **does not re-pad boundary cells after mutation**, so boundary neighbors can read stale padded values;
- uses `int(grid[c])` and rule-specific scalar semantics.

TS `_stepCellwise` clones `work`, reads current `work`, and updates it; boundary reads re-resolve against updated cells. Original `RESEARCH_SUMMARY` correctly lists this and other gaps, but `FEATURE_GAP_ANALYSIS`, `OPEN_SOURCE_LANDSCAPE`, `UCA_ENGINE_BASELINE`, and `PERFORMANCE_TECHNIQUES` sometimes summarize more broadly. Known additional areas: Python/TS `randomize`/noise/init behavior, 3D `centered`, pattern bounds, expression scalar `n`, continuous boundary, no PRNG restoration. `ADR-005` must not claim parity until cross-engine tests prove it. **Do not use unproven sequential/random equivalence as a basis for worker/GPU/sparse acceleration.**

#### P1-10 — 3D semantics are supported in engines but not fully consistent or rendered

Current source + original research agree on 3D dense engines, but **3D `centered` initialization differs** (Python centered patch on z-only; TS centers on first axis then sets x/y=0), pattern placement is weak/inconsistent, and 3D pattern bounds are not uniformly checked. `renderGrid` renders a 2D slice (`z=0` path; no user-selected slice in source reviewed), not a full 3D renderer. `ADR-013` keeps 3D simulation, rendering, pattern interchange, and semantics separate. No GPU/sparse recommendation should assume 3D parity or viewer completeness.

#### P1-11 — Serialization is not complete replay/checkpoint evidence

Current `to_dict`/`toDict` output `{model,shape,dtype,generation,data}` for grid restoration; model JSON is separate. History, RNG state, seed, and order are not saved; Python `from_dict` requires model and can run initialization before overwriting data, while TS `fromDict` has different defaults (`game_of_life`, payload `dtype`, seed 0); `save`/`load` (Python) persist only `to_dict`, not full model; no schema for full checkpoint. Original `FEATURE_GAP_ANALYSIS` correctly says no history serialization, but `RESEARCH_SUMMARY` and `PROJECT_COMPARISON` can sound like complete save/restore. `ADR-014` does not claim current checkpoint parity; proposed future format must be versioned and tested. No external pattern standard (RLE/Life 1.05/MCL) is currently implemented.

#### P1-12 — `CAX` performance evidence has an unsupported “independent” entry

`PROJECT_COMPARISON` says project claim up to 2000x, independent paper not verified. But `PERFORMANCE_TECHNIQUES.md §11` says `CAX MIT: ICLR 2025 benchmarks/, tests/; author claim up to 2000x; independent Feb 2025 CPU/GPU Life/Lenia/Forest Fire ~8x GPU at largest; not re-run; semantic differences possible.` **No primary URL, hardware, workload, reproduction, output equality, or semantic-difference evidence for that independent ~8x claim is supplied.** `REFERENCES.md` lists only arXiv/ICLR relationship not independently verified. **Downgrade to `UNVERIFIED` / project-author claim or add a primary citation.** Do not count it in `CAX` performance score without evidence. `CAX` itself and MIT license remain valid.

### 3.3 P2 findings

- **P2-01 — `TesseraGrid` scoring conflict explicitly flagged.** Table rank 5 score **70** vs breakdown **62**; maintenance note places `MIT verified` in maintenance score; table and final ranking disagree. Original known examples are confirmed. `James-HoneyBadger/TesseraGrid`, MIT, `docs/performance.md`, benchmark methodology are source-supported; **performance not reproduced**. Current `pushed_at` 2026-12-01 is a source-posting timestamp, not a release date. See P0-05.
- **P2-02 — `Golly` source/release/license precision.** Canonical SourceForge `https://sourceforge.net/projects/golly/`; `golly.sourceforge.io`; `GollyGang/golly` 404 not canonical. Current SourceForge RSS lists `golly-5.1`, source `golly-5.1-src.tar.gz`, `README`, release files dated **2026-11-15** (UTC 04:03). Original says release 5.1 observed; `PROJECT_COMPARISON` says exact stable license URL not verified. `LICENSE_AND_SECURITY_REVIEW` says `GPL-2.0-or-later` + `COPYING`; `REFERENCES` says same + source tarball; `PROJECT_CATALOGUE` says GPL + `COPYING`, stable SPDX not verified. These are not necessarily contradictory, but **fresh tarball/license verification is incomplete**; my fresh full-tarball streaming recheck timed out. Use source snapshot + `COPYING`, not a fabricated GitHub URL, and require legal review. `Golly` source paths cited are from inspected snapshot, not all rechecked. Massive-generation ~1e30 claim remains project-reported.
- **P2-03 — `Golly Ready` source/name/license precision.** Canonical `GollyGang/ready`; product name **Ready**; GPL-3.0-only; current source `COPYING.txt`, default branch `gh-pages`; `CI builds no tests` vs `no functional test suite established`, old release 0.11.0. `GPU`/OpenCL/VTK, CPU fallback, mesh/3D, runtime rules are source claims, not UCA parity. No source copy without GPL review.
- **P2-04 — `FLAMEGPU2` commercial-license precision.** Current GitHub `AGPL-3.0-only`, repository `LICENSE.md`, **and README says commercial license option**; original generally captures both but GitHub API `AGPL-3.0` alone is insufficient. Current `pushed_at` 2026-12-01, release `v2.0.0-rc.5` earlier date in original. Agent-based, not dense CA core; strong CI/tests does not resolve AGPL. `ADR-016` and no-copy policy.
- **P2-05 — `HexLife` canonical/source conflict.** `REFERENCES` uses `https://github.com/chirs/hexlife`, no license; `PERFORMANCE_TECHNIQUES` uses `a-statefull/HexLife`, MIT, no commits since 2023-10-04. **Both tested GitHub API URLs currently return 404.** Source/worker/transfer evidence came from earlier read-only inspection; current canonical, license, maintenance, and no-pool conclusion need recheck. Do not use `HexLife` as adoption evidence or merge it with `LifeGame`. `MIT` source evidence is not sufficient if canonical no longer resolves.
- **P2-06 — `NetLogo` license/source-register incompleteness.** `FEATURE_GAP_ANALYSIS` says GPL-2.0; current `NetLogo/NetLogo` GitHub `LICENSE` is **GPL-2.0** and repo not archived. But `REFERENCES.md` has no NetLogo license entry; other NetLogo statements are “not verified canonical here” / BehaviorSpace external; documentation/data/component exceptions are not reviewed. `GPL-2.0-only` vs historical SPDX `GPL-2.0` needs precise legal reading. NetLogo is an **agent-based platform**, not a conventional dense CA engine or UCA-contract source. BehaviorSpace evidence is project-source, not re-run; no source-copy policy follows.
- **P2-07 — `CellularAutomata.jl` aliases must remain distinct.** Two real MIT repos, `natj/CellularAutomata.jl` and `MartinuzziFrancesco/CellularAutomata.jl`, observed; original says multiple lineages not merged. `PROJECT_COMPARISON` scores MartinuzziFrancesco while some prose says canonical repo verified. `REFERENCES` says both MIT. **Do not merge source, maintenance, APIs, tests, or benchmarks.** Keep aliases and commit separate.
- **P2-08 — `CAX` name vs `CellPyLib`.** `CellPyLib` `https://github.com/lantunes/cellpylib`, Apache-2.0; `CAX` `https://github.com/maxencefaldor/cax`, MIT. Original section title `CellPyLib JAX CAX` can imply lineage; current source says separate authors/projects. `CAX` is JAX/Flax `ComplexSystem`; NCA is a subcategory, not conventional UCA rule. `CAX` `FlowLenia` reference does not rescue FlowLenia’s own license status. `CAX` source-path issues in P1-02.
- **P2-09 — `casim` MIT does not cover bundled third-party code.** Current `third_party`, Lua, Qt/OpenGL dependencies; root MIT is not transitive proof. Original notes `third_party` not at all. No safe reuse. `casim` name/project course report and Qt/OpenGL source conflict with `minimal Rust`. See P1-01.
- **P2-10 — `GPU.js` register shallowness.** Canonical `gpujs/gpu.js`, MIT, current source, version `2.24.1`, CPU fallback, WebGL/WebGPU claims; original `SOURCE_INSPECTED` but no `source_paths`; performance not reproduced and no deterministic CA contract. `PERFORMANCE_TECHNIQUES` says CPU fallback, `PROJECT_COMPARISON` says active. No app adoption.
- **P2-11 — `Sandspiel` case duplicate.** `Sandspiel` in catalogue, `Sandspiel`/`SandSpiel` in prose; canonical `MaxBittker/sandspiel`, MIT. Falling-sand not general CA; no contract. `PERFORMANCE_TECHNIQUES` uses `gpujs` spelling in one place vs `gpu.js`. Use canonical names/aliases once.
- **P2-12 — `GOLDE` duplicated across groups.** `PROJECT_COMPARISON` direct ranking and technical references both include GOLDE; `PERFORMANCE_TECHNIQUES` cross-links; `REFERENCES` includes it once. Final recommendation says technical reference. **Deduplicate; choose one classification.** `RyanJK5/GOLDE`, MIT, C++23 HashLife, Life-only. Performance/CI/source details are source facts, not UCA reproductions. `golback`/`johnhw/hashlife` are separate.
- **P2-13 — `UCA` version/baseline mismatch.** `UCA_ENGINE_BASELINE.md` title says `v0.1.0`; package says `uca-engine 1.0.0`; changelog says `v0.1.0`; semantic contract says `docs/SEMANTICS.md v1.0`; web `0.0.0 private`; `PERFORMANCE_TECHNIQUES` says nonopts at `v0.1.0`. **Use “app v0.1.0 per changelog” vs “package uca-engine 1.0.0” vs “contract SEMANTICS v1.0” separately; title should not call package v0.1.0.** Current original already notes both in body.
- **P2-14 — Application documentation conflicts leak into research.** `README` says web 73 passed while verify reports 93; original `CHANGELOG`/audit texts have historical counts; `docs/AUDIT_REPORT` has stale totals then later 294; `docs/SEMANTICS` says `empty` background while source uses 0; `docs/SEMANTICS` says expression clamp + warn while source only clamps; `docs/PERFORMANCE` v0.1.0 vs package 1.0.0. Original research can rely on actual `scripts/verify.sh` output, not stale prose. No app source change in this audit.
- **P2-15 — Source paths and commit pinning.** `REFERENCES` uses “source inspected” without a commit; `SOURCE_INSPECTED` plus current `main` can change. `docs/research` originals have `snapshot=2026-12-01`. **Pin canonical URL + tag/commit + license file + source path + retrieval date** before implementation. Guessed repos noted `NOT_FOUND` should not be cited. Failed current checks are `UNVERIFIED`, not silently retained as `VERIFIED`.
- **P2-16 — `PROJECT_CATALOGUE` schema is loose.** JSON itself parses; 30 projects incl UCA. `status` vocabulary exists, but `license` strings aren’t normalized SPDX, `UNKNOWN` vs `NO_LICENSE_FOUND` isn’t always consistently applied, `source_paths` aren’t always present, `maintenance` isn’t uniform, `docs` fields aren’t consistently checked, and `project_reported_claims` isn’t uniformly separated. `UNKNOWN license` is not no-license; `SOURCE_INSPECTED` isn’t `VERIFIED`. Keep machine-readable output but add `canonical_alias`, `evidence`, `checked_at`, `commit`, `license_url`, `source_commit`, `maintenance`, `uncertainty`.
- **P2-17 — Original safety language can overstate.** `UCA_ENGINE_BASELINE` says no silent clamping/strict; `PERFORMANCE` says no silent precision; `RESEARCH_SUMMARY` says no silent conversion. Actual source differs in known edges (`from_array`, `empty`, `background`, `n`, `randomize`, `padding`, `pattern`, `schema`, `continuous`, `history`). Safety conclusion is scoped to verified synchronous shared fixtures, not every input. No new app safety audit performed.
- **P2-18 — Security review is explicitly not complete.** Original correctly says no fuzzing, no sandbox escape test, no dependency audit, no SBOM, no secrets scan, no provenance, no formal threat model. `casim` Lua, `Golly Ready` runtime rules, `CAX` Python/JAX, `GPU-Cellular-Automata` CUDA, unlicensed repos, and original bundled code require separate security review. **No candidate was executed, which reduces my current risk but is not a candidate security audit.** `ADR-015`.
- **P2-19 — `CAX` `src/cax/cs/` vs references nuance.** `src/cax/cs/` exists; `src/cax/core/cs.py` exists. Original `PROJECT_COMPARISON` uses `src/cax/core/` + `src/cax/cs/`, which is not automatically wrong, but source references elsewhere use wrong `src/cax/systems`. Correct `src/cax/core/perceive` and `core/update`. No performance implication.

### 3.4 P3 findings

- **P3-01 — `Unknown` vs `no license found` should always be distinct.** Original mostly does this; normalize for machine use.
- **P3-02 — `source-level inspected` should not imply tests run.** Original often says no untrusted tests; improve wording `READ_ONLY_SOURCE_REVIEWED`.
- **P3-03 — `dormant` is inference.** Last push, release, not archived, active CI are facts; dormant project posture is judgment. `CellPyLib`, Lenia, gpu-io, `GOLDE`, etc. should say which basis. No claim of inactivity from stars.
- **P3-04 — `independent measurement` needs source.** Third-party measured report can be independent without being reproduced, but citation is mandatory. `CAX ~8x` P1-12 is currently missing.
- **P3-05 — Scoring tie policy.** Original doesn’t specify tie order. `DynamicGrids` vs `CAX`, `Golly` vs `CAX`, etc. need deterministic tie or say order not comparable.
- **P3-06 — `open-source` vs `no license`.** Original repeatedly calls projects open source, then notes no license. For no-license candidates, say public source, not necessarily open source. UCA itself no license. No change without approval.
- **P3-07 — `not verified` vs `not implemented`.** Original distinguishes mostly; `V`, `N`, `U`, `UNKNOWN`, `NOT_FOUND`, `NO_LICENSE_FOUND` should not be collapsed. `continuous` parity not proof of app absence; `worker` empty directory not proof no browser Web Worker possible. Keep `NOT VERIFIED` separate from `NOT IMPLEMENTED`.
- **P3-08 — Original `RESEARCH_SUMMARY` already records many UCA gaps.** Its P0/P1/P2/P3 original roadmap and implementation gaps are useful; my audit does not delete them. `RESEARCH_SUMMARY` says no app changes, no benchmark reproduction, no legal/security review. Good.

---

## 4. Evidence and source quality

### 4.1 Conflicts / duplicates / missing references

| Category | Finding | Required correction |
|---|---|---|
| Canonical URL | FlowLenia `maxencefaldor` vs `erwanplantec`; `maxencefaldor` currently 404; `erwanplantec` canonical but no license | canonical `erwanplantec/FlowLenia`, license `NO_LICENSE_FOUND`, pin checked commit |
| Canonical URL | GPU-Cellular-Automata `bryanoliveira/GPU-Cellular-Automata`, `kyriakosskordilis/GPU-Cellular-Automata`, `bryanoliveira/GPU-Cellular-Automata` conflated with `bryanoliveira/cellular-automata`; tested names 404; current `dcagigas/GPU-Cellular-Automata` GPL-3 | separate two projects; canonical `dcagigas`; verify commit/source; no merging |
| Canonical URL | `GollyGang/golly` guessed vs SourceForge canonical; `GollyGang/ready` separate | use SourceForge Golly; separate Ready; no fake GitHub |
| Canonical URL | `agar3s/js-revca` vs `dmishin/js-revca`; `waleedasif322/TesseraGrid` vs `James-HoneyBadger/TesseraGrid`; `CAX` `src/cax/systems` vs current `src/cax/cs` | preserve original `NOT_FOUND`; canonical current |
| Canonical URL | HexLife `chirs/hexlife` vs `a-statefull/HexLife`; both currently 404 | `UNVERIFIED`; no adoption; no current no-license conclusion solely from 404 |
| Project alias | `CellularAutomata.jl` two lineages | `natj/...` vs `MartinuzziFrancesco/...`, no merge |
| Project alias | `Sandspiel`, `SandSpiel`, `GPU.js`/`gpujs`, `FLAMEGPU`/`FLAMEGPU2`, `Golly Ready`/`Ready`, `NCA`/`NCAtorch` | canonical name + alias; no merge |
| Project duplicate | `GOLDE` direct + technical; `CAX` direct + technical; `Golly` direct + technical; `CellPyLib`, `Lenia`, etc. | duplicates in output only if explicitly `same project, two roles`; scoring not counted twice |
| Source path | CAX, DynamicGrids, CellPyLib stale paths; `src/perceive.py`, `src/update.py`, `src/systems`, `src/core`, `src/grids`, `src/wrappers`, `src/rng`, `src/nks_rule`, `src/rules.py`, `src/reversible`, `src/asynchronous` | current tree + commit; mark not found |
| Source path | Golly `Source`/`src`, `Golly Ready` `Source`/`src`, `GOLDE` names, `Sandspiel` `cells`, `GPU-Cellular-Automata` `ca_cuda`, `measurements`, `tests`, `examples`; original sometimes source-inspected, my current check not complete | pin source snapshot and mark unchecked `NOT VERIFIED` |
| Performance reference | `CAX` independent ~8x Feb2025 no URL; `CAX` ICLR up to2000x not independently verified; `GOLDE` no source URL in `REFERENCES`; `SIMDgameoflife` blog no primary artifact; `GPU-Cellular-Automata` paper/path conflicts; `TesseraGrid` no reproduction; `HexLife` no current canonical | primary source + methodology + hardware + workload + output equality + no silent `not re-run`; otherwise `UNVERIFIED` |
| Benchmark methodology | `PERFORMANCE` uses “independent-ish”, “independent” incorrectly in `CAX`, “project claim / identified methodology, not independent measurement” elsewhere; no output-equality proof for external projects | consistent `PROJECT_AUTHOR`, `THIRD_PARTY_REPORT`, `REPRODUCED_LOCALLY` |
| UCA schema | `strict additionalProperties` vs actual schema/runtime; `boundary.background` vs `model.background`; `cell_type`/`cellType` vs `dtype`; `n sum` vs actual `n count==1`; `randomize resets RNG` vs actual no; history cap vs no cap; nonfinite rejected vs source accepts | correct prose; add tests; no app change in this task |
| Licensing | FlowLenia MIT vs no license; `casim` MIT vs unknown canonical; `GPU-Cellular-Automata` GPL + canonical mismatch; `HexLife` MIT + missing repo; `Golly` stable SPDX ambiguity; `FLAMEGPU` GitHub API vs README commercial; `NetLogo` license source not registered; UCA no license | recheck primary raw license + commit; `NO_LICENSE_FOUND`, `UNKNOWN`, `NOT_FOUND`, `COPYLEFT`, `PROPRIETARY`, `NOT_LEGAL_REVIEWED` distinct |
| Evidence vocabulary | `VERIFIED`, `SOURCE_INSPECTED`, `PROJECT_REPORTED`, `PROJECT_CLAIM`, `ASSESSMENT`, `INDEPENDENT`, `NOT_REPRODUCED`, `UNKNOWN`, `NOT_VERIFIED`, `NOT_FOUND`, `NO_LICENSE_FOUND`, `U`, `N`, `P`, `V` mixed | map `PROJECT_CLAIM`→`PROJECT_REPORTED`, `UNKNOWN`/`NOT_VERIFIED` not no-license; no `VERIFIED` without primary evidence |
| Missing references | `CAX ~8x`, `GOLDE` source URL, `HexLife` canonical, `NetLogo` license registration, `GPU.js` source paths, `FlowLenia` current license, `GPU-Cellular-Automata` actual canonical, `CAX` paper/ICLR source, `Golly` fresh license artifact, `GPU-Cellular-Automata` paper link original source register, `UCA license intent`, `UCA package provenance`, `casim third-party` | add evidence register entries; unknown if not checked |

### 4.2 Claims original research generally gets right

- UCA contract-first model-as-data; strict JSON intended; no arbitrary model code; restricted expression; no GPU/worker/sparse/WASM/plugin currently; no scientific validation; no universal `sequential` parity; no PRNG restoration; no complete history replay; Canvas2D current; no `SharedArrayBuffer`; no COOP/COEP requirement; no SAB by default; no AGPL/no-license reuse; no independent external benchmark.
- Original `RESEARCH_SUMMARY` known-gap list is unusually honest: sequential stale padding, continuous boundary, 3D init/patterns, expression corners, `additionalProperties`, no PRNG restoration, no full `schema` enforcement, etc. **Keep it; reconcile contradictory summaries to it.**
- Original performance policy says correctness first, fixed workload, hardware, versions, rendering, output equality, no fast-math, no reordering PRNG, no GPU for sequential/random, separate rendering, no estimates, no `ring shift`, no worker pool for one grid, no silent precision change. Keep.
- Original feature gap classifications distinguish implemented vs insufficiently tested, planned, unknown; no external feature treated as UCA. Keep and strengthen.
- Original license gate distinguishes concept reimplementation from source reuse; no GPL/AGPL automatic rejection but review; no no-license copying. Keep.
- Original roadmap correctness-first P0/P1, safe optimization, worker, optional sparse/WebGPU, feature tracks; no precise speed/time estimates. Keep; adjust incorrect project facts and licensing.

---

## 5. Scoring audit (Phase 2)

### 5.1 Original framework

`PROJECT_COMPARISON.md` says weights are qualitative engineering assessments, not measured market scores; integers only for ranking; unknown lowers confidence but isn’t silently converted to zero; license separate; concept vs source-copy separate. **Those principles are sound.** Problem is not weights; problem is arithmetic and factual inputs.

| Criterion | Weight |
|---|---:|
| Functional relevance to UCA | 25 |
| Architecture and extensibility | 20 |
| Correctness / deterministic semantics | 15 |
| Performance / scalability | 10 |
| Testing / engineering | 10 |
| Maintenance / activity | 10 |
| Docs / usability | 5 |
| Interoperability | 5 |
| **Total** | **100** |

### 5.2 Arithmetic conflicts observed

No corrected totals are computed here because underlying facts are disputed. Original rank numbers are preserved only as **original claims**.

| Project | Table score | Detailed breakdown total / conflict |
|---|---:|---|
| DynamicGrids.jl | 85 | 22+18+12+8+9+8+4+4=**85**; table OK; source paths stale |
| CAX | 82 | 19+18+10+9+9+9+4+4=**82**; table OK; source paths/facts conflict; performance citation missing |
| Golly | 82 | 20+17+13+9+8+8+4+3=**82**; table OK; license/source not fully verified; original says not re-read final |
| CellPyLib | 72 | 18+16+11+5+8+5+4+5=**72**; table OK; current source paths need correction |
| TesseraGrid | **70** | 15+14+10+7+8+8+4+4=**62**; **conflict**; `MIT verified` listed under maintenance; canonical `pushed` not release |
| CellularAutomata.jl | **69** | 15+13+10+7+7+8+4+5=**66**; **conflict**; distinct aliases not scored separately |
| Vivarium | **78** | 16+17+11+8+9+8+4+5=**67**; **conflict**; `no build/test CI verified` vs detailed `no CI verified`, source current not rechecked |
| GOLDE | **80** | 17+18+13+9+9+8+3+3=**72**; **conflict**; duplicated in groups; source license okay; performance not reproduced |
| Golly Ready | **72** | 16+15+11+8+8+7+4+3=**68**; **conflict**; `CI builds no tests` vs `no tests verified` |
| casim | 55 | 12+11+8+6+6+6+3+3=**55**; total OK, facts incorrect; `MIT verified` conflicts with uncertainty |
| js-revca | 59 | 13+11+10+5+6+5+4+5=**59**; table OK; dormant not equivalent no tests; license okay |
| FLAMEGPU2 | **80** | 16+17+11+9+10+8+4+5=**72**; **conflict**; license `AGPL-only` API + commercial README; not dense CA |
| sandspiel | **60** | 12+12+9+7+6+7+3+4=**58**; **conflict**; not general CA |
| GOLDE technical `T5` | **72** | no independent breakdown in technical section; conflicts with direct **80** and breakdown **72**; choose one |
| FLAMEGPU2 technical `T12` | **80** | no independent breakdown in technical section; conflicts with direct **80** + breakdown **72** |

### 5.3 Ranking conflicts

- Table order/rank uses one total while detailed breakdown uses another. `TesseraGrid` table rank5 score70 but breakdown62; `Vivarium` rank7 78 vs67; `GOLDE` rank8 80 vs72; `Golly Ready` rank9 72 vs68; `CellularAutomata` rank6 69 vs66; `sandspiel` rank13 60 vs58; `FLAMEGPU` rank12 80 vs72.
- Overall ranking order does not match table order: e.g. `CAX` table82, `GOLDE` table80 but output puts `CellPyLib` before `GOLDE`; `Vivarium` table78 output after `CellPyLib`; `TesseraGrid` uses70 in table but62 in breakdown; `FLAMEGPU` table80 output last with no score in line. **If rank is meaningful, regenerate it from one normalized score set. If rank is narrative, don’t call it score order.**
- `GOLDE` appears in both groups and technical list; says technical reference in narrative but no single final classification.
- `CAX` appears in both groups; duplication explicitly noted but not deduplicated.
- `Golly` appears in both; duplication noted.
- Technical `game-of-life-webgl`, `SIMDgameoflife`, `FLAMEGPU`, no-license cases not counted in direct ranking in some sections, but naming/license differences should be machine-consistent.
- `NetLogo-style sweeps referenced in Lane E but not verified canonical here` cannot support best scientific reference; actual NetLogo is separate and source checked externally in my audit, not in original source register.

### 5.4 Score policy recommendation

1. **Do not claim recomputed totals in this audit.** Original values are `ORIGINAL-CLAIM`, not verified totals.
2. Require every score cell to link to evidence ID in `EVIDENCE_REGISTER.md`; no bare `pushed_at` in maintenance plus license in another cell.
3. Compute `sum` in a separate validation step; require table score = breakdown score = final rank score.
4. State `license gate` separately; no score points for license unless explicitly documented.
5. `Unknown` should produce `UNSCORED`/`CONFIDENCE=LOW`, not arbitrary zero or full score.
6. Separate `fit`, `correctness`, `performance`, `evidence confidence`, `maintenance`, `license`, `adoption recommendation`. No single 100-point number can capture all.
7. `TesseraGrid` score **62** is only the original breakdown total; **table/rank 70 is only original table**; neither is my recomputed score.
8. Keep duplicate project entries only as aliases/roles; do not double-count in rankings.

---

## 6. Technical idea classification and ADR linkage

See `TECHNIQUE_CLASSIFICATION.md` for exhaustive mapping. Core linkage:

| Idea | Audit classification | ADR |
|---|---|---|
| Contract-first model-as-data JSON | **PROVEN-LOCAL** | ADR-001 |
| Exact update order, boundaries, precision | **PROVEN-LOCAL**; edge parity not exhaustive | ADR-002, ADR-003, ADR-005 |
| Python+TS+naive reference + byte-identical fixtures | **PROVEN-LOCAL** for verified scope | ADR-003 |
| Mulberry32 exact PRNG | **PROVEN-LOCAL**; no current restore | ADR-004 |
| Synchronous CPU fallback | **PROVEN-LOCAL**; future worker requirement | ADR-006 |
| Module worker + transferables | **EXPERIMENTAL / PROVEN-EXTERNAL NOT UCA** | ADR-007 |
| SharedArrayBuffer / Atomics | **UNNECESSARY default**; **EXPERIMENTAL** optional later | ADR-007 |
| Dense typed arrays | **PROVEN-LOCAL** | ADR-008 |
| Sparse/unbounded / HashLife | **EXPERIMENTAL / UNNECESSARY current** | ADR-008, ADR-017 |
| Double buffering / staged writes | **PROVEN-LOCAL synchronous**; precise sequential semantics needed | ADR-009 |
| Snapshot history | **PROVEN-LOCAL**; no RNG replay | ADR-010 |
| Rendering separation / Canvas2D | **PROVEN-LOCAL**; rendering not measured | ADR-011 |
| WebGPU / WebGL GPU compute | **EXPERIMENTAL**; optional synchronous only | ADR-012 |
| 3D engine vs 3D rendering | **PROVEN-LOCAL engine scope**; **UNVERIFIED full parity**; 3D slice current | ADR-013 |
| Model serialization vs full replay | **PROVEN-LOCAL model + grid JSON**; **NOT IMPLEMENTED checkpoint** | ADR-014 |
| Safe expression vs arbitrary plugins | **PROVEN-LOCAL safe expression**; **NOT IMPLEMENTED sandboxed plugins** | ADR-015 |
| UCA license | **UNRESOLVED / NO LICENSE**; no change without approval | ADR-016 |
| Safe CPU optimization after profiling | **UNVERIFIED per technique**; no output change | ADR-017 |

---

## 7. Prioritized recommendations (Phase 6 / Phase 7)

**No precise implementation time, effort, or performance gain is estimated.** Order reflects risk and dependency, not measured speed. P0–P3 refer to **research correction and implementation readiness**, not a claim current UCA has a P0 bug. No implementation is performed here.

### P0 — before relying on dossier/adoption

1. **P0-A: Resolve UCA licensing separately.** Maintainer explicitly chooses no-license/proprietary, permissive, copyleft, dual, or defer; add approved `LICENSE`, metadata, NOTICE, contributor/data rights only in a separate authorized change. Until then no reuse. **Do not auto-select MIT/Apache or modify files in this task.**
2. **P0-B: Correct canonical license facts.** Remove FlowLenia `maxencefaldor`, mark current `erwanplantec/FlowLenia` **no license found**, not MIT. Remove `kyriakosskordilis` and `bryanoliveira/GPU-Cellular-Automata`, use `dcagigas/GPU-Cellular-Automata`, GPL-3, separate `bryanoliveira/cellular-automata`, and require legal review. Correct `casim`, `HexLife`, `Golly`, `FLAMEGPU2`, `NetLogo`, `GPU.js`, `Golly Ready`, `CellularAutomata.jl`, `CAX` evidence. Re-pin at a commit.
3. **P0-C: Fix UCA semantic research.** `dtype` not `cellType/cell_type`; top-level `background`; `n=1` + `t=sum`; `and/or/not` operators; actual `randomize`; `clear`; `reset`; `step_back`; no PRNG restore; history default not cap; no full schema runtime strictness; no nonfinite rejection claim; no history serialization. `synchronous` scoped claims remain.
4. **P0-D: Repair scoring.** Make totals/ranking internally consistent; remove incorrect `casim` and `GPU-Cellular-Automata` score inputs; don’t call table70 TesseraGrid62 total “verified70”; no empirical ranking from unknowns. Original data retained only as original claims.
5. **P0-E: Separate evidence levels.** `PROJECT_AUTHOR` vs `THIRD_PARTY_REPORT` vs `REPRODUCED_LOCALLY` vs `UNKNOWN`; `SOURCE_INSPECTED` vs `VERIFIED`; `NO_LICENSE_FOUND` vs `UNKNOWN` vs `NOT_FOUND`; no `independent` without source. No candidate execution/install.
6. **P0-F: Full synchronous parity gate before acceleration.** Keep `scripts/verify.sh`, Python+TS+naive reference, byte-identical generated fixtures, int32 exact, float32 `1e-6`, Mulberry32 draw order, no silent semantic change. Do not use current `sequential`/`random` unproven parity as baseline.

### P1 — next research + correctness work before features

1. **Parity hardening:** reproduce actual source differences with tests before changing anything. Python sequential stale boundary padding; Python/TS boundary reads; continuous `dead`, `background`, `sigma`; `n` scalar edges; expression `%`, logical, rounding, nonfinite, unknown names, `r`; noise `truncate` vs round; `random_states`; `empty`; `clear`; `randomize`; `reset`; `step_back`; 3D `centered`; pattern 3D; `from_array`; `clear`/RNG; history alias. `ADR-005`, `ADR-009`, `ADR-010`, `ADR-014`.
2. **Schema/runtime alignment decision:** strict JSON Schema vs runtime unknown-key policy; `rule`/`initialization` `additionalProperties`; id; name; finite; background; `from_array`; aliases `source/expression`; `parameters`. Version any change. `ADR-001`, `ADR-003`, `ADR-014`.
3. **PRNG semantics decision:** no reset claims; explicit capture/restore; no silent PRNG change; no reordering; test randomize/reset/clear/stepBack; `ADR-004`.
4. **Correct research source register:** current CAX/DynamicGrids/CellPyLib/FlowLenia/GPU-Cellular-Automata/HexLife paths; commit; license URL; no guessed URLs; `ADR-016`.
5. **Benchmark revalidation:** UCA rerun on controlled same hardware, plus correctness and memory; external only if independently reproducible. No worker/GPU/sparse assumptions. `ADR-017`.
6. **CI/security baseline:** tests; schema; no app code in this task; later dependency audit/SBOM/license scanning; no untrusted scripts. `ADR-015`.
7. **Worker prototype only after semantics:** module worker; no pool; batching; structured errors; cancellation; versioned requests; output parity; main-thread fallback; no SAB. `ADR-006`, `ADR-007`.
8. **History/replay versioning:** grid; RNG; seed; order; model; initialization; generation; history policy; schema version; `ADR-010`, `ADR-014`.
9. **Plugin policy:** safe data and restricted expression; no dynamic untrusted JS/Python; capability-bound extensions only after contract/security; no source-copy. `ADR-015`.
10. **3D/render work:** separate 3D semantics and slice; pattern schema; output parity; rendering performance; `ADR-013`.

### P2 — next cleanup

- Pin `docs/research` evidence snapshot and normalize catalogue fields; preserve unknowns; no need to inspect every long-tail project before using `UNVERIFIED`.
- Fix duplicates (`GOLDE`, `CAX`, `Golly`, `Sandspiel`, `HexLife`, `CellularAutomata`, `GPU-Cellular-Automata`, `GPU.js`, `casim`) and case.
- Correct `README` test count vs actual verify in a separate app change; no app change here.
- Clarify `source` vs `expression`, `continuous` vs `float32`, app `v0.1.0` vs package `1.0.0` vs semantics `v1.0`, `Golly Ready` vs `Ready`, `FLAMEGPU` vs `FLAMEGPU2`, `NCA` vs `NCAtorch`.
- Correct `PERFORMANCE_TECHNIQUES` history cap, `CAX` independent measurement, `GOLDE` source, `GPU-Cellular-Automata`, `HexLife`, `CAX` source paths, `nonfinite`, `randomize`, `n`.
- Keep `UNKNOWN`, `NOT_VERIFIED`, `NOT_FOUND`, `NO_LICENSE_FOUND`, `PROJECT_REPORTED` explicit; don’t infer no license from unavailable page.
- Add license/security scan only in later authorized implementation, not this research-only task.

### P3 — optional, no urgent effect

- Add reproducible research-artifact schema; `checked_at`, `source_commit`, `source_path`, `license_source`, `evidence_id`, `notes`.
- Add machine-readable conflict list and score arithmetic check; tie policy; source-alias normalization.
- Add long-tail source inspection as needed; nonexhaustive candidate count doesn’t block correctness of key recommendations.
- Add independent legal review; separate code license, docs, data/fixtures/patterns, third-party notices; `NOT_LEGAL_REVIEWED`.
- Add separate scientific literature review for Lenia/FlowLenia/NCA/epidemiology; source code license and scientific claims are distinct.
- Keep original snapshot plus current recheck date; stale facts are expected, not hidden.

### Proposed sequencing (not a time estimate)

`P0 research corrections` → `P1 synchronous parity + schema/RNG semantics + benchmark methodology` → `P2 evidence/catalogue cleanup` → optional `P1/P2 worker` → optional `P1/P2 safe CPU` → optional `P2/P3 sparse/HashLife` → optional `P2/P3 WebGPU` → separate feature tracks. **No implementation in this task.**

---

## 8. Final verdict

### What is reliable

- **UCA scope:** current local `scripts/verify.sh` passed; `synchronous` shared-fixture claims are narrow and credible; no GPU/worker/sparse/full-plugin/checkpoint currently; no app source modified.
- **Original research intent:** evidence-based, no candidate execution, no package install, no source copying, no fabricated benchmark, explicit unknowns, honest UCA limitations, license gate, correctness-first recommendations.
- **Key projects:** CellPyLib, CAX, DynamicGrids.jl, Golly, Ready, FLAMEGPU2, Lenia, js-revca, TesseraGrid, Vivarium, gpu-io, GOLDE, Sandspiel, GPU.js, GPU-CA, `bryanoliveira/cellular-automata`, CAGPU, GPU-Life, OpenCL-Life, SIMDgameoflife, HashLife, golback, NCAtorch, Growing NCA, epiabm are real projects; but **license/source/version facts need correction as listed.**
- **Technical insight:** optional worker/WebGPU/sparse/WASM should remain behind explicit semantic version + full parity + CPU fallback + no PRNG reorder; safe CPU/rendering optimizations need profiling; no speed promise.

### What is not reliable without correction

- Existing ranking/totals; incorrect project canonical URLs; inaccurate `casim`; inaccurate FlowLenia MIT; inaccurate `GPU-Cellular-Automata` source/license; `HexLife` canonical; `CAX` source registration; stale `DynamicGrids`/`CellPyLib`; `CAX ~8x independent`; unsupported `randomize resets`; `n` semantics; `cell_type/cellType`; `boundary.background`; strict-schema overstatement; `TS cap64`; full checkpoint inference; `GPU-Cellular-Automata` score; `TesseraGrid` total; `UCA v0.1.0` title vs `uca-engine1.0.0` vs `SEMANTICS v1.0`.
- No independent legal or security conclusion; no independent external benchmark; no claim original search was exhaustive.

### Explicit limits

- No app source was modified; no research original was modified; no candidate package installed; no untrusted script/build/test run; no external code copied; no license changed; no `docs/adr/` file created; no `scripts/verify.sh` re-run in my audit; no `scripts/bench.py` re-run; no candidate test run; no scientific proof; no legal advice; no security audit; no exhaustive project list; no current source-commit pin for every project; no full `git history`.
- `PROJECT_CATALOGUE` `30 projects` means 29 external + UCA in the original list, **not** 30 external or exhaustive discovery; original `OPEN_SOURCE_LANDSCAPE` says at least30 candidate projects where evidence exists. Count is not quality or adoption.
- No P0 current `synchronous` app bug is claimed; P0 is research/adoption safety.

### Deliverables

1. `RESEARCH_QUALITY_AUDIT.md` — independent 8-section Phase1–7 audit, conflicts, scoring, P0–P3.
2. `EVIDENCE_REGISTER.md` — source/evidence register, current rechecks, performance provenance, UCA anchors.
3. `TECHNIQUE_CLASSIFICATION.md` — proven/unverified/experimental/unnecessary classification with scope.
4. `ADR_PROPOSALS.md` — proposed ADRs, including all requested dimensions; no accepted app change.
