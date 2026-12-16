# Research summary

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

## 1. Executive summary

UCA Engine already has a **strong correctness core**. The most important finding is not that it lacks features; it is that its normative cross-language contract is stronger than most inspected open-source CA projects.

UCA's verified strengths:

- model-as-data
- strict schema + cross-field validation
- Python/NumPy engine
- TypeScript typed-array engine
- independent naive Python reference
- byte-identical generated shared fixtures
- cross-language PRNG contract
- 1D/2D/3D
- 4 boundary modes
- synchronous + sequential + random
- 13 rule types
- int32 + float32
- strict history + reset semantics
- `MAX_CELLS=2^24`
- `MAX_STATES=65536`
- `MAX_OFFSETS=4096`
- `scripts/verify.sh` full verification gate
- measured synchronous performance on stated host

**Verified local command, 2026-12-01, Linux WSL2 x86_64, Node v24.21.0, Python 3.14.4:**

```bash
scripts/verify.sh
```

Result:

```text
PASS all gates green
```

Python **201 passed**; shared model validation; **9 patterns ok**; byte-identical fixture regeneration; TypeScript; **93 web tests**; Vite build.

UCA performance source, `docs/PERFORMANCE.md`, says:

- Linux x86_64
- Python 3.14.4
- NumPy 2.5.5
- no GPU
- 3 warmups
- timed mean
- `scripts/bench.py`

**Synchronous** numbers:

| model | cells | ms/step | steps/s | Mcells/s |
|---|---:|---:|---:|---:|
| `game_of_life` | 9,600 | 0.65 | 1,533 | 14.7 |
| `game_of_life` | 120,000 | 1.81 | 553 | 66.4 |
| `game_of_life` | 1,000,000 | 25.5 | 39 | 39.2 |
| `brian_s_brain` | 120,000 | 4.11 | 243 | 29.2 |
| `forest_fire` | 120,000 | 392 | 2.5 | 0.31 |
| `rock_paper_scissors` | 120,000 | 2.12 | 472 | 56.6 |
| `cyclic_ca` | 40,000 | 2.92 | 342 | 13.7 |
| `lenia` | 10,000 | 10.6 | 94 | 0.94 |
| `rule110` | 40,000 | 0.27 | 3,765 | 151 |

**Sequential** `game_of_life` 9,600:

- **194 ms/step**
- **5.1 steps/s**
- **0.05 Mcells/s**

No external performance number is treated as a UCA number.

---

# 2. UCA baseline

## Semantic core

Normative: `docs/SEMANTICS.md` **v1.0**.

Required model fields:

```text
id name dimensions states neighborhood boundary update rule
```

Dimensions: **1,2,3**.

States: **2..65536**.

Boundaries:

```text
periodic dead reflective clamp
```

Updates:

```text
synchronous sequential random
```

Cell types:

```text
int32 float32
```

Custom neighborhood:

- max **4096**
- zero excluded
- duplicates removed
- sorted lexicographic
- out-of-range padding according to boundary
- synchronous center padded with original/current cell for `self` when no explicit zero offset

PRNG: **Mulberry32**, exact 32-bit, seed 0, full-grid draw order. See `docs/SEMANTICS.md`.

History: **default 64 snapshots** (`history_limit`, configurable; no hard cap in source).

---

## 13 rule types

1. `life`
2. `generations`
3. `elementary`
4. `totalistic`
5. `cyclic`
6. `majority`
7. `immigration`
8. `stochastic_fire`
9. `excitable`
10. `epidemic`
11. `vegetation`
12. `continuous`
13. `expression`

Details in `UCA_ENGINE_BASELINE.md`.

---

## Expression language

Shared model-data expression language, not arbitrary code execution:

- variables: `s`, `n`, `t`, `x`, `y`, `z`, `g`, `r`
- constants `pi`, `e` in TS; Python `_CONSTANTS` works despite allowlist differences
- operators + - * / % < > <= >= == != `and` `or` `not`
- functions `if`, `min`, `max`, `floor`, `abs`, `r`
- restricted recursive-descent parser
- no filesystem/network/shell
- expression parity differences documented in `FEATURE_GAP_ANALYSIS.md`

---

## Rendering

- Canvas2D
- `Uint32Array` + `ImageData`
- single `putImageData`
- one `drawImage`
- no GPU
- no worker implementation
- 3D renders 2D slice `z=0`
- history memory = `history_limit * cells * 4` bytes approximately

---

# 3. Candidate landscape

Discovery across **more than 30** open-source projects. Shortlist **>=12**. Source inspection **>=6**. Full tables in `PROJECT_COMPARISON.md`; machine-readable `PROJECT_CATALOGUE.json`; citations in `REFERENCES.md`.

## Direct competitors shortlist

1. CellPyLib — **Apache-2.0**
2. CAX — **MIT**
3. DynamicGrids.jl — **MIT raw license; API NOASSERTION noted**
4. Golly — **GPL-2.0-or-later**
5. Ready — **GPL-3.0-only**
6. Lenia — **MIT**
7. FlowLenia — **NO_LICENSE_FOUND / UNKNOWN** (canonical `erwanplantec/FlowLenia`; do not copy)
8. js-revca — **MIT**
9. TesseraGrid — **MIT**
10. CellularAutomata.jl — **MIT**
11. Golly `bgolly` — same Golly GPL project
12. Seagull — **Not verified canonical/license**
13. `casim` — **MIT**, canonical `JuniMay/casim`
14. `gerzin` — **Not verified canonical/license**
15. CellPyLib-style NCA / `NCAtorch` — NCA adjacent; not same CA semantics

---

## Technical-reference shortlist

1. Vivarium WebGPU — **MIT**
2. gpu-io — **MIT**, dormant
3. GOLDE HashLife — **MIT**
4. Golly HashLife — **GPL-2.0-or-later**
5. FLAME GPU 2 — **AGPL-3.0-only + commercial**, avoid
6. Sandspiel — **MIT**
7. GPU.js — **MIT**
8. bryanoliveira/cellular-automata — **MIT**
9. GPU-Cellular-Automata — **GPL-3.0**, canonical `dcagigas/GPU-Cellular-Automata`
10. `js-revca` Margolus — **MIT**
11. CellPyLib reversible/asynchronous — **Apache-2.0**
12. CAX JAX NCA — **MIT**
13. `SciPy convolve2d` technique — reference; no code copied
14. `TesseraGrid` benchmark methodology — **MIT**
15. DynamicGrids.jl processors — **MIT**
16. HashLife Gosper 1984 — paper reference, not license analysis

---

# 4. License snapshot

## UCA itself

**No `LICENSE`, `LICENSE.txt`, `COPYING`, or `NOTICE` found.** No Python/web package license field found. Therefore UCA's own distribution license is **Unknown**. Not "MIT". Not "Apache". Not "public domain".

Recommended next step: the maintainer must make an explicit licensing decision. No license is selected by this research. Neutral options to evaluate include MIT, Apache-2.0, BSD-3-Clause, MPL-2.0, and GPL-3.0; see `ADR_PROPOSALS.md` ADR-016 and `FINAL_RESEARCH_AUDIT.md`.

## Permissive external

- **MIT**: CellPyLib-adjacent CAX, DynamicGrids.jl raw license, Lenia, js-revca, TesseraGrid, Vivarium, gpu-io, GOLDE, Sandspiel, CellularAutomata.jl, FLAME GPU commercial note etc. FlowLenia is **not** in this list (no license found).
- **Apache-2.0**: CellPyLib; some Apache-2.0 web components.
- **BSD**: variants; verify exact clauses.
- **CC**: content licenses vary; not automatically code license.

## Copyleft

- **GPL-2.0-or-later**: Golly
- **GPL-3.0-only**: Ready
- **GPL-3.0**: GPU-Cellular-Automata etc.
- **AGPL-3.0-only**: FLAME GPU2 + commercial option; avoid.

## No license / unknown

No-license repositories may still be readable, but not safe to copy. UCA must not vendor them. Several lane-B candidates, `gpu-cellular-automata` etc., have **no license found**. **Not verified** is not the same as no license.

See `LICENSE_AND_SECURITY_REVIEW.md`.

---

# 5. Architecture findings

## What UCA does uniquely well

- **Contract-first**, not duplicated APIs only
- **normative semantics** plus generated fixtures
- **three independent implementations**: Python, TypeScript, naive reference
- **cross-language deterministic PRNG**
- **same model data in browser + Python**
- **strict normalized validation**
- **int32 exact + float32 tolerance**
- **mode-specific parity**, no overclaiming sequential/random
- **full verification script**
- **clear honest limitations**
- no arbitrary model code execution

## What stronger external projects offer

- **CellPyLib:** API shape, `BaseRule`, reversible/asynchronous modes, tests.
- **DynamicGrids.jl:** type-driven rules, wrappers, processors, sparse, outputs.
- **Golly:** `lifealgo`, sparse unbounded, HashLife, `RuleLoader`, pattern I/O, CLI.
- **GOLDE:** canonical HashLife DAG, base-case table, caches, cancellation.
- **CAX:** JAX/Flax, arbitrary N-dim, XLA, NCA/research, keyed RNG.
- **Lenia/FlowLenia:** continuous CA; scientific claims separate.
- **js-revca:** reversible Margolus + `is_invertible`.
- **Vivarium:** WebGPU, ping-pong, transferable/worker + recovery.
- **gpu-io:** WebGL2/WebGL1 fallback + ping-pong + typed layers.
- **FLAME GPU2:** agent scalability but license issue.
- **Ready:** runtime reaction-diffusion + OpenCL + mesh 3D.

Full architecture in `ARCHITECTURE_DEEP_DIVE.md`.

---

# 6. Performance findings

## UCA baseline

Synchronous vectorized dense CA is strong. Life **39-66 Mcells/s** on stated host. 1M-cell Life **25.5 ms/step**. `rule110` can be faster due small neighborhood + simple kernel. Lenia costs due 729 offsets. Stochastic `forest_fire` slower due full-grid random arrays and PRNG order. Sequential **~300x slower** structural immediate visibility. No GPU/worker/sparse. History overhead.

## External techniques

Safe UCA ordering:

1. cache + reuse + neighbor tables
2. cache blocking + SIMD
3. bit-packed 2-state
4. worker + transferable
5. sparse HashLife optional
6. sync-only GPU optional
7. WASM last

Caution:

- **SharedArrayBuffer requires cross-origin isolation** COOP/COEP
- workers improve responsiveness, not raw CPU total
- WebGPU not available on all WSL2/headless environments
- GPU PRNG differs
- no silent precision changes
- no GPU sequential/random

Full evidence `PERFORMANCE_TECHNIQUES.md`.

---

# 7. Correctness caveats found

## Strong

- fixture pipeline robust
- strict validation robust
- exact PRNG contract robust
- no silent precision conversion in `spec`

## Known implementation vs contract gaps

- Python sequential padded in-place updates stale boundary padding vs TS work-array re-resolution.
- Python reflective repeatedly folds p.
- Python/TS random neighbor-order can differ by boundary behavior in sequential/random.
- `ContinuousRule` boundary handling differs Python padded vs TS skipped null.
- Python 3D `centered` z differs; TS `centered` x/y differ; 3D patterns weakly specified.
- `_apply_pattern` weak dimension checks.
- expression language not identical in all corners:
  - Python `_ALLOWED_VARS` is `{s,n,t,x,y,z,g}`; `r` is handled as a function, not a variable
  - `pi`/`e` are constants in both engines, not variables
  - Python scalar `n` = count of neighbours equal to 1; TS uses the same `nCount` definition, but boundary/OOB corner cases are not exhaustively parity-tested
  - NumPy modulo/logical/rounding details not fully tested for parity
- Python reads the top-level `background` property (default 0); `boundary` is a string. Earlier wording referencing `boundary.background` was incorrect.
- Python doesn't fully enforce JSON Schema `additionalProperties`; `additionalProperties:false` is set only at the top level and in `neighborhood`.
- `step_back` doesn't restore RNG.
- history snapshots aren't immutable in TS public typed arrays.
- CLI model resolution not identical.
- Version metadata is inconsistent: Python package `uca-engine` 1.0.0, `CHANGELOG.md` v0.1.0, `docs/SEMANTICS.md` v1.0, web package 0.0.0 private. This is a documentation/release-label inconsistency, not a functional defect.

These are **implementation facts**, not proof that shared tests always expose them. Recommended action: tests before changes. See `FEATURE_GAP_ANALYSIS.md`.

> **Parity update (2026-12-03).** A three-way harness (`shared/parity/`, 115 cases) closed three of the items above: Python's stale padded halo under `sequential`/`random` (fixed with `axis_preimages`), Python/TS stochastic draw order (pre-drawn row-major arrays for `stochastic_fire`/`epidemic`/`vegetation`), and Python's scalar/constant `expression` crash. Result: 106 `EXACT`, 9 `TOLERANCE` (Lenia), 0 divergent. Still open and unchanged: `step_back` does not restore RNG, history snapshots are not immutable, 3D `centered`/patterns remain weakly specified, `additionalProperties` is only partially enforced, version metadata is inconsistent, and initialisation `noise` rounding is not parity-tested. `expression` has no independent oracle, so its 14 cases are Python↔TypeScript only.

---

# 8. Feature gaps

Status taxonomy in `FEATURE_GAP_ANALYSIS.md`.

## Not implemented in UCA

- no GPU
- no Web Worker simulation
- no SharedArrayBuffer
- no OffscreenCanvas worker rendering
- no sparse grid
- no unbounded world
- no HashLife
- no reversible CA
- no scientific Lenia-specific guarantee
- no NCA backend
- no JAX backend
- no WASM backend
- no GPU PRNG parity
- no distributed execution
- no model registry
- no streaming huge worlds
- no physics validation
- no proof of scientific correctness

Some `web/src/workers/` directory exists but is empty. `NOT IMPLEMENTED` means code absent; `NOT VERIFIED` means untested.

---

# 9. Recommended roadmap

## Immediate

1. **Maintainer licensing decision** (no license selected or added by this dossier; see ADR-016).
2. Verify no vendored code.
3. Add CI security checks + SBOM.
4. Add tests for known parity gaps.
5. Fix only verified bugs with contract updates.

## Next

1. Safe synchronous optimizations.
2. Neighbor cache + cache blocking + SIMD.
3. Bit-packed 2-state backend.
4. Worker + transferable buffers.
5. One worker first.

## Later

1. Sparse/HashLife optional backend.
2. WebGPU/WebGL sync-only backend.
3. WASM optional backend.
4. JAX optional backend.
5. Reversible CA separate semantics.
6. Scientific feature track separate from contract core.

---

# 10. Research method and reproducibility

Repo inspected first. No app source modified. No candidate packages installed. No untrusted scripts executed. No source copied. No temporary clones needed. No fabricated benchmarks. Evidence labels used.

Snapshot date: **2026-12-01**. Versions can change. Recheck licenses before adoption. Unknown facts remain unknown.

---

# 11. Deliverables

- `OPEN_SOURCE_LANDSCAPE.md`
- `UCA_ENGINE_BASELINE.md`
- `PROJECT_COMPARISON.md`
- `ARCHITECTURE_DEEP_DIVE.md`
- `PERFORMANCE_TECHNIQUES.md`
- `FEATURE_GAP_ANALYSIS.md`
- `LICENSE_AND_SECURITY_REVIEW.md`
- `ADOPTION_ROADMAP.md`
- `REFERENCES.md`
- `RESEARCH_SUMMARY.md`
- `PROJECT_CATALOGUE.json`

All under `docs/research/`.
