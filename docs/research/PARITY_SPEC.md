# Parity specification — UCA Engine v1.0

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

Status: normative for this repository's cross-engine parity claims.
Date: 2026-12-03
Contract: `docs/SEMANTICS.md` v1.0. Where this document and
`docs/SEMANTICS.md` disagree, `docs/SEMANTICS.md` wins and this document is a
defect.

## 1. Purpose and scope

This specification defines what "parity" means for the two production engines
and the independent reference implementation:

| Engine | Location | Role |
|---|---|---|
| Python | `python/uca_engine/` | production engine (`numpy`) |
| TypeScript | `web/src/simulation/` | production engine (typed arrays) |
| Reference | `scripts/reference_impl.py` | independent naive oracle, no shared code |

Parity is a statement about **observable simulation output**, not about code
structure, performance, rendering, or API shape.

### In scope

- Model validation for the 20 models in `shared/models/` and for explicit model
  dictionaries used by the parity suite.
- Dense 1D, 2D and 3D grids.
- `int32` and `float32` dtypes.
- Boundaries `periodic`, `dead`, `reflective`, `clamp`.
- Updates `synchronous`, `sequential`, `random`.
- All 13 rule types in the registry (`life`, `generations`, `elementary`,
  `totalistic`, `cyclic`, `majority`, `immigration`, `stochastic_fire`,
  `excitable`, `epidemic`, `vegetation`, `continuous`, `expression`).
- Seeded PRNG consumption for stepping, random update order, and stochastic
  rules.
- Initialisation `from_array` inside the parity suite (initialisation itself is
  covered by the older `shared/fixtures/initialization.json` gate, not by this
  matrix).
- Expression grammar and evaluation for the documented operators/functions.

### Out of scope

- Web Worker offload, WebGPU/WebGL, sparse or unbounded grids.
- Rendering output, colour maps, viewport behaviour.
- Performance or memory parity.
- History/RNG state serialisation (not implemented; see gap analysis).
- CLI presentation, experiments, analysis and visualisation.
- Cross-mode comparison: `sequential`/`random` results are never compared with
  `synchronous` results. They are different automata by contract (§4 of
  `SEMANTICS.md`).

## 2. Parity levels and status vocabulary

Every tested configuration receives exactly one status:

| Status | Meaning | Acceptance |
|---|---|---|
| `EXACT` | Integer or otherwise discrete output is identical in every cell of every compared generation. | zero differing cells |
| `TOLERANCE` | `float32` output agrees within the declared absolute tolerance in every cell of every generation. | `max|a-b| <= 1e-6` |
| `MODE_SPECIFIC` | A configuration is only meaningful inside one update/boundary mode and is compared only there. | same-mode evidence recorded |
| `DIVERGENT` | At least one compared cell differs beyond the declared rule. | first divergence recorded |
| `UNTESTED` | No executed test exists for the configuration. | never reported as verified |
| `UNSUPPORTED` | At least one engine or the oracle rejects the configuration by contract. | rejection recorded |

The master vocabulary also names "known divergence" (L5). In the machine
matrix this is represented by `DIVERGENT` plus an explanation; the project does
not currently ship a knowingly accepted divergence.

Mapping to the five research levels:

| Level | Matrix status |
|---|---|
| L1 exact | `EXACT` |
| L2 numerical tolerance | `TOLERANCE` |
| L3 mode-specific | `MODE_SPECIFIC` (with `EXACT`/`TOLERANCE` evidence inside the mode) |
| L4 untested | `UNTESTED` |
| L5 known divergence | `DIVERGENT` |

## 3. Comparison protocol

### 3.1 Input identity

All engines receive the **same case object**: the same validated-shaped model
dictionary, the same explicit shape, the same initial flat grid, the same seed,
and the same generation count. Initialisation is therefore excluded from the
rule/boundary comparison: a difference cannot be masked or caused by a
different initialisation path.

### 3.2 Compared values

Frames are the raw grid values after each generation (`generation 1..N`), in
row-major flattened order. Float frames are compared **before** 6-decimal JSON
rounding. `to_dict()`/`toDict()` rounding is a serialisation rule, not a
comparison rule.

Rationale: rounding two independently computed values to 6 decimals can move
them across the `1e-6` boundary (observed during harness construction). The
fixture gate keeps the serialisation rounding; the parity gate does not.

### 3.3 Tolerance

- `int32`: exact equality, tolerance `0`.
- `float32`: absolute tolerance `1e-6` per cell, matching `SEMANTICS.md` §5.10
  and §9. Relative error is not used, because cell values may be zero.
- No tolerance is applied to integer-valued outputs of any rule.

### 3.4 Divergence report

On failure the harness records, for the first differing cell:

- generation index (0-based frame index),
- flat cell index and multi-dimensional coordinate,
- value from each engine,
- absolute difference,
- maximum absolute difference over all frames.

Engine errors are recorded separately per engine and always make the case
`ERROR` (reported in prose as a failure, never as a pass).

### 3.5 Three-way and two-way evidence

- Default: Python↔reference, TypeScript↔reference, Python↔TypeScript.
- `expression` is two-way only: `reference_impl.py` deliberately refuses
  `rule.type == "expression"`. A two-way result is labelled
  `comparison: python_vs_typescript` and never counted as independently
  verified.
- A configuration with a reference error and a Python/TypeScript agreement is
  `EXACT` or `TOLERANCE` **with an explicit oracle limitation**, not
  `UNSUPPORTED`. `UNSUPPORTED` is reserved for rejected configurations.

## 4. PRNG rules

1. Mulberry32 is normative and byte-identical across engines.
2. `random` update order is descending Fisher-Yates, one draw per iteration,
   exactly as `SEMANTICS.md` §4.
3. `stochastic_fire` and `epidemic` draw two full-grid arrays per generation,
   row-major, before any write. `vegetation` draws three. This holds in **all**
   update modes. Draw count is therefore independent of traversal order.
4. `expression`'s `r()` draws once per cell during traversal. In `synchronous`
   mode the order is row-major. In `sequential`/`random` it follows traversal
   order; the contract does not fix a cross-engine order beyond that, and the
   suite only requires the same engine mode to agree.
5. No engine may consume extra draws for branches that are not taken. Pre-drawn
   arrays enforce this structurally.
6. `step_back` never rewinds the PRNG; this is contract, not a parity defect.

## 5. Boundary rules

- `periodic`: wrap modulo size (Python `np.pad(mode="wrap")`, TS modulo
  resolution).
- `dead`: out-of-bounds neighbours read `background` (default `0`).
- `reflective`: mirror without repeating the edge cell (`np.pad(mode="symmetric")`
  and the TS fold).
- `clamp`: repeat the edge cell (`np.pad(mode="edge")` and the TS clamp).
- In `sequential`/`random`, a write must be visible through **every** padded
  alias that resolves to the written cell. A stale halo is a bug.
- `continuous` uses the same boundary values; no renormalisation is permitted
  beyond the fixed kernel normalisation.

## 6. Expression rules

- Bindings: `s`, `n` (neighbours equal to 1), `t` (neighbour sum), `x` (last
  axis), `y` (middle, 0 in 1D), `z` (first, 0 unless 3D), `g` (generation),
  `r()`.
- Constants: `pi`, `e`.
- Operators: `+ - * / %`, comparisons, `and or not`.
- Functions: `if`, `min`, `max`, `floor`, `abs`.
- Division by zero yields `0`.
- Result: `floor(v + 0.5)`, clipped to `[0, states-1]`.
- A scalar (0-dimensional) result is broadcast over the grid; shape mismatches
  remain errors. This is required for constant expressions such as
  `if(pi > 3 and e > 2, 1, 0)`.

## 7. Fixture and reproducibility policy

- `shared/parity/cases.json` is generated by `scripts/parity_cases.py`.
- `shared/parity/expected.json` is generated by
  `scripts/gen_parity_fixtures.py` from the unrounded reference frames.
- Both must be byte-reproducible: `python scripts/gen_parity_fixtures.py --check`.
- `scripts/parity_check.py` executes the three engines live and is the
  authoritative parity gate.
- `docs/research/PARITY_MATRIX.json` is regenerated from the same run by
  `scripts/gen_parity_matrix.py`; it is evidence, not a hand-maintained claim.
- A configuration is "verified" only if it has a case, the case executed, and
  the result is recorded. Everything else is `UNTESTED`.

## 8. Claim boundary

The strongest supportable claim after this pass is:

> For the 115 recorded configurations, the Python and TypeScript engines agree
> exactly (integers) or within `1e-6` (float32), and both agree with the naive
> reference on the 101 configurations the reference implements. The statement
> does not extend to untested combinations, to rendering, or to history/RNG
> checkpointing.

This is a claim about the tested matrix, not a proof over the full 936-point
cross-product.
