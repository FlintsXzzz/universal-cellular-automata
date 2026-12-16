# Parity gap analysis — UCA Engine

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

Date: 2026-12-03
Basis: `shared/parity/cases.json`, `shared/parity/expected.json`,
`docs/research/PARITY_MATRIX.json`, `scripts/parity_check.py`.

## 1. Three coverage measures

### 1.1 Rule-family coverage — 13/13 (100%)

Every rule type in the registry appears in at least one executed case:

| Rule | Cases | Rule | Cases |
|---|---:|---|---:|
| `life` | 22 | `elementary` | 6 |
| `cyclic` | 14 | `epidemic` | 6 |
| `expression` | 14 | `vegetation` | 6 |
| `totalistic` | 11 | `immigration` | 5 |
| `stochastic_fire` | 10 | `generations` | 2 |
| `continuous` | 9 | `excitable` | 1 |
| `majority` | 9 | | |

All 20 shared-library models appear in the `core-*` family.

### 1.2 Configuration-level coverage — 115 cases

- 101 cases have three-way evidence (Python, TypeScript, reference).
- 14 `expression` cases have two-way evidence only (Python ↔ TypeScript).
- 106 `EXACT`, 9 `TOLERANCE`, 0 `DIVERGENT`, 0 engine errors.
- Dimensions: 1D 7, 2D 104, 3D 4.
- Update modes: `synchronous` 79, `sequential` 18, `random` 18.
- Boundaries: `dead` 57, `periodic` 42, `reflective` 8, `clamp` 8.
- dtypes: `int32` 106, `float32` 9.

### 1.3 Full-combination coverage — 115/936 ≈ 12.3%

Raw cross-product: 13 rules × 4 boundaries × 3 updates × 3 dimensions ×
2 dtypes = 936. Not every point is valid (for example `elementary` is 1D-only,
`continuous` is synchronous-only by contract, and `generations` needs at least
three states), so the effective denominator is smaller than 936. The project
does **not** enumerate the constraint-satisfying cross-product, so 12.3% is a
conservative lower bound, not a precise coverage percentage.

**Do not read 12.3% as "87.7% unknown behaviour".** The matrix is
hypothesis-driven: it targets every rule family, every boundary, every update
mode, both dtypes and all three dimensions, and it covers the combinations most
likely to expose boundary or ordering defects. It is still not exhaustive.

## 2. Gaps, prioritized

### P0 — limits on the strongest claim

1. **Expression has no independent oracle.** `reference_impl.py` refuses
   `expression`, so all 14 expression cases verify only Python ↔ TypeScript.
   A shared misunderstanding of `SEMANTICS.md` would pass. Closing this needs a
   third, separately written expression evaluator (naive AST interpreter), not
   more cases against the same two implementations.
2. **Immediate-visibility modes cover 8 rule types, not 13.** The `update-*`
   family exercises `life`, `totalistic`, `cyclic`, `majority`,
   `stochastic_fire`, `epidemic`, `vegetation`, `immigration`; expression adds
   two more. `generations`, `elementary`, `continuous`, `excitable` have no
   cell-wise cases. `continuous` is contractually synchronous-only, so the
   meaningful gap is `generations`, `elementary`, `excitable`.
3. **3D is thin: 4 cases.** Two Life variants (Moore and 6-face custom) and one
   totalistic variant plus one expression `z` case. There is no 3D library
   model, no 3D `centered` initialisation, no 3D pattern, and the studio renders
   only the `z = 0` slice. The engines pass what is tested; claims about 3D
   should stay narrow.
4. **float32 is Lenia only.** All nine float cases are `continuous`. No float32
   case exists for another rule, because the schema's other models are `int32`.
   That matches the library, but it means "float32 parity" is a statement about
   the continuous rule, not about a general float pipeline.
5. **Initialisation is outside the parity matrix.** The suite uses
   `from_array` so rule/boundary comparison is clean. `random`,
   `random_states`, `noise`, `centered` and `pattern` are covered by
   `shared/fixtures/initialization.json`, but that gate compares each engine to
   rounded fixture data, not three-way raw frames. The known noise-rounding
   difference (`int32` truncation vs rounding) is therefore still a documented
   caveat rather than a resolved parity result.

### P1 — coverage gaps worth closing next

6. **History, reset, `clear`, `randomize`, `step_back`.** No parity case
   compares these sequences. They are API-level behaviour with different
   implementations (mutable arrays vs copies) and a real risk of drift. The
   contract intentionally does not rewind the PRNG, but the *sequences* should
   be tested.
7. **Serialization.** `to_dict`/`toDict` is compared to nothing. Field names,
   rounding, statistics keys, and `from_dict` round-trips are unverified across
   engines.
8. **Seed provenance.** Neither engine records the seed in the serialized
   snapshot. That is a product gap, not a parity divergence, but it limits
   reproducibility claims.
9. **`UNSUPPORTED` combinations are not enumerated.** `asynchronous_random_subset`
   is rejected by both engines; the parity suite does not assert the rejection
   three ways. Adding negative cases would turn a prose claim into evidence.
10. **`generations` (2 cases) and `excitable` (1 case).** They appear, but one
    configuration each is not a rule-family guarantee. `generations` only
    appears through `brians_brain` and `star_wars`; `excitable` only through its
    native 2D periodic model.

### P2 — explicitly out of scope

11. Rendering, viewport, palette, and 3D slice behaviour.
12. Performance, memory, and worker offload.
13. Sparse/unbounded grids, GPU backends, reversible rules.
14. Cross-mode equivalence (`sequential` vs `synchronous`) — scientifically
    invalid by contract and not a goal.

## 3. What the gaps do *not* undermine

- The synchronous integer path is strongly covered: 79 synchronous cases across
  all 13 rule types, four boundaries and both dtypes.
- The two production engines agree on every one of the 115 cases, including the
  14 expression cases where no independent oracle exists.
- The three-way gate covers 101 cases, including every non-expression rule and
  every boundary.
- The defects found in this pass (sequential halo, stochastic draw order,
  expression scalar shape) are now covered by permanent regression tests, not
  just a one-off run.

## 4. Minimum work to strengthen the next claim

In order:

1. Independent expression evaluator (closes the only two-way family).
2. Cell-wise cases for `generations`, `elementary`, `excitable`.
3. Initialisation three-way raw comparison (`random`, `random_states`,
   `noise`, `centered`, `pattern`), including a decision on `noise` rounding.
4. State-lifecycle cases (reset/clear/randomize/step_back) and serialization
   round-trip.
5. Broaden 3D: one 3D library model or explicit 3D pattern/centered case.
6. Negative cases for `UNSUPPORTED` configurations.
