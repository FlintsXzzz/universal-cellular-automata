# Parity validation report — UCA Engine

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

Date: 2026-12-03
Verdict: **Parity verified with limitations.**
Scope: 115 recorded configurations, 101 with three-way evidence and 14
expression configurations with two-way evidence.

## 1. Method

Three independently executed engines receive the same case object:

1. **Python** `uca_engine.core.Simulation` in-process.
2. **TypeScript** `web/src/simulation/Simulation`, executed with `vite-node`.
3. **Reference** `scripts/reference_impl.py`, a naive per-cell oracle that
   imports no `uca_engine` code.

The case object contains a full model dictionary, explicit shape, explicit
initial grid, seed and generation count. Initialisation is therefore not part
of the comparison. Frames are raw values after each generation, compared
without 6-decimal serialisation rounding.

Acceptance:

- `int32`: exact equality.
- `float32`: absolute tolerance `1e-6` (contract §5.10/§9).
- `sequential`/`random`: compared only against the same mode.
- Expression: two-way only; the reference deliberately refuses the rule.

A failure records generation, flat index, coordinate, per-engine values,
absolute difference, and maximum difference.

## 2. Commands and results

All commands run from the repository root unless stated.

```bash
# 1. Generate and check the parity fixtures
python/.venv/bin/python scripts/gen_parity_fixtures.py
python/.venv/bin/python scripts/gen_parity_fixtures.py --check
# → 115 cases; 101 reference-backed; 14 two-way; byte-identical

# 2. Live three-way gate
python/.venv/bin/python scripts/parity_check.py shared/parity/cases.json
# → cases: 115  counts: {'EXACT': 106, 'TOLERANCE': 9}

# 3. Python suite (includes the permanent parity tests)
cd python && .venv/bin/python -m pytest -q
# → 326 passed, 14 skipped in 4.43s

# 4. Web suite
cd web && npx vitest run
# → 12 files, 197 passed in 4.21s

# 5. Typecheck
cd web && npm run typecheck
# → no output (pass)

# 6. Full gate
scripts/verify.sh
# → passed: 9   failed: 0   all gates green
```

`scripts/verify.sh` runs: Python suite, every library model validates, every
pattern parses, fixture determinism (full mode), parity fixture reproducibility,
web typecheck, web tests, three-way parity, web build.

### Environment

Linux `6.18.58.1-microsoft-standard-WSL2` x86_64; Python 3.14.4; NumPy 2.5.5;
Node v24.21.0; npm 11.19.0; Vitest 2.1.9; Vite 5.4.11 (build reported
`vite v5.4.21`); TypeScript 5.6.3. 8 GB RAM.

### Result distribution

| Status | Cases |
|---|---:|
| `EXACT` | 106 |
| `TOLERANCE` | 9 |
| `DIVERGENT` | 0 |
| engine error | 0 |

All nine `TOLERANCE` cases are Lenia (`continuous`, float32) across
`core`, four boundaries and four dtype cases. Python and TypeScript agree with
each other exactly on those cases; the tolerance is needed only against the
float64 reference accumulation.

## 3. Divergences found and resolved

### 3.1 Python cell-wise boundary halo (10 cases)

**Symptom.** `update-game_of_life-periodic-sequential`, generation 0, cell
`[0, 7]`: Python `0`, reference `1`, TypeScript `1`. Same class affected
`totalistic_demo`, `cyclic`, `majority`, `rock_paper_scissors` with `periodic`,
in both `sequential` and `random`.

**Diagnosis.** Python padded the grid once, wrote each new value to the
canonical padded position only, and then read later cells from a padded array
whose wrapped halo still held the previous generation. TypeScript resolved each
neighbour against the live work grid. `SEMANTICS.md` §4 requires immediate
visibility, so Python was wrong.

**Fix.** `python/uca_engine/core/grid.py` adds `axis_preimages(size, pad,
boundary)`, mapping each canonical coordinate to every padded position that
resolves to it (`wrap`, `symmetric`, `edge`; `constant` has one canonical
position). `python/uca_engine/core/simulation.py::_step_cellwise` writes a new
value to the Cartesian product of those preimages. The read path is unchanged,
so synchronous performance is unaffected.

**Regression evidence.** The ten cases moved from `DIVERGENT` to `EXACT`;
`test_axis_preimages_match_numpy_padding` validates the mapping against NumPy
padding for four boundaries and four `(size, pad)` pairs including `pad = 0`.

### 3.2 Stochastic draw order and consumption (12 cases)

**Symptom.** `update-{epidemic_sir,vegetation,forest_fire}-{dead,periodic}-
{sequential,random}` diverged from the reference. For `epidemic` periodic and
`vegetation` dead-random, Python and TypeScript also diverged from each other.

**Diagnosis.** Both engines drew random values lazily inside `cell_value`, so
the number of draws depended on which cell was visited and which branch was
taken. The reference, the rule docstrings, and
`shared/fixtures/rng_consumption.json` all state the normative rule: two
full-grid arrays per generation for `stochastic_fire`/`epidemic`, three for
`vegetation`, row-major, drawn before any write. The TS vegetation order also
differed from Python's conditional draws.

**Fix.** A per-generation hook (`Rule.begin_generation` /
`Rule.beginGeneration`) draws the arrays before the update branch and before
Fisher-Yates. `cell_value`/`cellValue` index the pre-drawn arrays at `ctx.i`.
This is implemented in both engines for all three stochastic rules.

**Contract clarification.** `docs/SEMANTICS.md` §4 now states that these rules
pre-draw full-grid arrays in every update mode, so draw count is independent of
traversal order; expression `r()` remains per-cell during traversal.

**Regression evidence.** The twelve cases moved to `EXACT`;
`test_stochastic_draws_are_pre_drawn_for_cellwise_updates` checks the next
three PRNG outputs after one step against a fresh `Mulberry32` advanced by
`2n`/`2n`/`3n` draws plus the Fisher-Yates draws for `random`.

### 3.3 Python expression scalar shape (1 case)

**Symptom.** `expr-constants` raised
`ValueError: operands could not be broadcast together with remapped shapes
[original->remapped]: (2,2) and requested shape (0,2)`.

**Diagnosis.** A constant expression returned a 0-dimensional value; assigning
it to the grid produced a 0-d array, and the next `np.pad` failed. The
contract requires scalar results to apply to every cell.

**Fix.** `ExpressionRule.step_sync` converts the result to float64, broadcasts
only when the shape differs from the grid, then rounds and clips. Genuine shape
mismatches remain errors.

**Regression evidence.** `expr-constants` is `EXACT` (two-way);
`test_expression_scalar_result_broadcasts_over_the_grid` covers the behaviour
directly.

### 3.4 Hypotheses tested and not confirmed

- **Continuous `dead` boundary (Python pads, TS skips).** The structural
  difference is real, but all nine Lenia boundary/dtype cases agree within
  `1e-6`, including `dead`. Skipped reads contribute nothing and the kernel is
  normalised over the full offset set, so the difference is not observable
  under the current contract. Recorded as a structural risk, not a divergence.
- **3D unsupported.** Both engines support 3D; earlier harness failures were
  caused by retaining a 2D `defaultSize` on 3D variants. With a 3D
  `defaultSize`, the four 3D cases pass. 3D rendering remains a slice, which is
  out of scope.
- **6-decimal rounding as divergence.** The first harness run compared two
  independently rounded float values and produced false divergences at exactly
  `1e-6`. Comparing raw frames removed the artefact. Fixtures still use the
  contract's 6-decimal serialisation.

## 4. Source modifications

| File | Change | Reason |
|---|---|---|
| `python/uca_engine/core/grid.py` | `axis_preimages` | correct immediate visibility in padded cell-wise updates |
| `python/uca_engine/core/simulation.py` | import; preimage writes; `ctx["i"]`; call `begin_generation` | boundary fix + stochastic hook |
| `python/uca_engine/rules/__init__.py` | base hook; pre-draws for fire/epidemic/vegetation; 0-d expression broadcast | contract conformance |
| `web/src/simulation/types.ts` | `EvalContext.i/r1/r2/r3` | stochastic hook state |
| `web/src/simulation/rules.ts` | `beginGeneration`; pre-draws and indexed `cellValue` | contract conformance |
| `web/src/simulation/simulation.ts` | call `beginGeneration`; set `ctx.i` | wire the hook |
| `docs/SEMANTICS.md` | §4 pre-draw clarification | remove ambiguity exposed by the fix |
| `scripts/verify.sh` | parity fixture + three-way gates | permanent enforcement |

New files: `scripts/parity_cases.py`, `scripts/parity_run.py`,
`scripts/parity_check.py`, `scripts/gen_parity_fixtures.py`,
`scripts/gen_parity_matrix.py`, `web/scripts/parity_run.ts`,
`shared/parity/cases.json`, `shared/parity/expected.json`,
`python/tests/test_parity.py`, `web/tests/parity.test.ts`.

No engine was changed merely to match the other. Each fix was justified by the
reference, the normative contract, or a normative docstring/fixture, and the
opposite direction was considered:

- Boundary: reference and TypeScript agreed; Python was the outlier.
- Stochastic: reference, docstrings and `rng_consumption.json` agreed; both
  engines were outliers.
- Expression: the contract requires scalar broadcast; Python was the outlier.

## 5. Test quality assessment

- Permanent tests replay `shared/parity/cases.json` against
  `shared/parity/expected.json` in both languages. They are not one-off
  scripts.
- The expected file is generated from the independent reference and is
  byte-checked. Neither engine writes it.
- The live `parity_check.py` gate runs all three engines, so a stale expected
  file cannot hide a regression.
- Float comparison uses raw frames and the contract tolerance; integer
  comparison is exact.
- Regression tests are targeted: boundary preimages, stochastic draw counts,
  expression scalar broadcast.
- Negative coverage is limited (see gaps): unsupported configurations are not
  asserted.

## 6. Gates

| Gate | Result |
|---|---|
| A — source verification | All prior claims used here were re-read in source; two earlier hypotheses (continuous boundary, 3D unsupported) were tested and not confirmed. |
| B — contract definition | `PARITY_SPEC.md` defines levels, statuses, comparison, tolerance, PRNG, boundary, expression and claim boundary. |
| C — test quality | 115-case matrix, permanent pytest + vitest replay, independent oracle for 101 cases, targeted regressions, byte-reproducible fixtures. |
| D — implementation correctness | Full `scripts/verify.sh`: 9 gates green; 326 Python passed / 14 skipped; 197 web passed; typecheck and build pass. |
| E — documentation integrity | Six parity documents; five research documents updated only where the new evidence changes their claims; SEMANTICS clarified. |
| F — repository safety | No staging, commit, reset, clean, branch switch, or deletion. Untracked baseline preserved. |

## 7. Limitations of this validation

- 14 expression cases have no independent oracle.
- 115 configurations are 12.3% of the raw 936-point cross-product (a lower
  bound; invalid combinations reduce the meaningful denominator).
- 3D coverage is four cases; no 3D pattern or centred initialisation.
- float32 coverage is Lenia only.
- Initialisation modes, history/reset, serialization, and negative
  (unsupported) configurations are not in this matrix.
- The suite proves agreement for these configurations; it is not a proof over
  all inputs.
