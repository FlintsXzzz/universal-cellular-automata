# Parity fixture catalogue

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

Date: 2026-12-03
Files:

| File | Size | Role |
|---|---:|---|
| `shared/parity/cases.json` | 121,843 B | 115 parity cases (model + shape + initial + seed + generations) |
| `shared/parity/expected.json` | 167,864 B | unrounded reference frames for 101 cases; `unsupported` list for 14 expression cases |
| `docs/research/PARITY_MATRIX.json` | generated | one evidence row per case + summary |

Reproduce:

```bash
python/.venv/bin/python scripts/gen_parity_fixtures.py          # write both files
python/.venv/bin/python scripts/gen_parity_fixtures.py --check  # byte-identical check
```

`expected.json` is generated from `scripts/reference_impl.py` using the same
unrounded replay as the live checker; it is not copied from either production
engine.

## 1. Design rules

1. **Explicit initial state.** Every case carries a flat `initial` array and is
   loaded with `initialize({"type": "from_array", "data": initial})`. Rule,
   boundary and update comparison therefore cannot be contaminated by an
   initialisation difference.
2. **Deterministic LCG, independent of both engines.** `deterministic_grid`
   uses `x = x * 1664525 + 1013904223` and derives states from the high bits.
   It is not Mulberry32 and is not taken from the reference's PRNG.
3. **No cross-mode comparison.** `sequential` and `random` cases are only
   compared with the same mode in the other engine and the reference.
4. **Small grids.** Largest 1D grid is 41 cells; largest 2D is 24×24 (Lenia);
   all parity runs finish in seconds on 8 GB RAM.
5. **Bounded generations.** 3–6 generations for most families; 5 for the core
   matrix. Long enough to expose boundary feedback, short enough to diagnose.
6. **Models are embedded.** Each case stores a full model dictionary, so a
   change to `shared/models/` changes the generated case file and is caught by
   `--check`.

## 2. Case families

### 2.1 `core-*` — 20 cases

One per shared-library model, native configuration, explicit initial grid,
5 generations. Shapes: 1D `[33]`; 2D `[10,10]`; 3D `[4,4,4]` where a model is
3D. Seeds are fixed per case (101 in the current generator).

Purpose: prove that every shipped model is accepted and steps identically in
all engines, independent of initialisation.

### 2.2 `boundary-*` — 28 cases

7 models × 4 boundaries, forced `synchronous`, shape `[8,8]`, 5 generations,
seed 211. Models: `game_of_life`, `totalistic_demo`, `cyclic`, `majority`,
`forest_fire`, `immigration`, `lenia` (`lenia` uses float32 and the 1e-6 rule).

Purpose: isolate boundary resolution. `periodic`, `dead`, `reflective` and
`clamp` are each exercised against a model whose rule reads neighbours on all
sides.

### 2.3 `update-*` — 32 cases

8 models × 2 boundaries (`dead`, `periodic`) × 2 updates (`sequential`,
`random`), shape `[8,8]`, 4 generations, seed 307. Models: `game_of_life`,
`totalistic_demo`, `cyclic`, `majority`, `epidemic_sir`, `vegetation`,
`forest_fire`, `rock_paper_scissors`.

Purpose: immediate-visibility semantics and PRNG draw order. This is the family
that exposed the Python padded-halo bug and the stochastic lazy-draw bug.

### 2.4 `dimension-*` — 6 cases

| ID | Configuration | Shape |
|---|---|---|
| `dim-1d-rule30` | elementary 1D, native | `[33]` |
| `dim-1d-vonneumann` | elementary with von Neumann | `[33]` |
| `dim-2d-gol` | Life 2D | `[8,8]` |
| `dim-3d-gol` | Life 3D, Moore radius 1 | `[4,4,4]` |
| `dim-3d-totalistic` | totalistic 3D | `[3,4,4]` |
| `dim-3d-custom-face` | Life 3D, 6 face offsets | `[4,4,4]` |

Purpose: dimension indexing, `x/y/z` ordering, offset expansion in 3D. The 3D
variants override `defaultSize` with a 3D shape so validation is genuine.

### 2.5 `dtype-*` — 4 cases

`lenia` (float32) × 4 boundaries, shape `[10,10]`, 4 generations, seed 503.

Purpose: float32 tolerance path across all boundary modes. These are the nine
`TOLERANCE` cases together with five of the `boundary-*`/`core-*` Lenia cases.

### 2.6 `edge-*` — 8 cases

| ID | Configuration |
|---|---|
| `edge-shape-1` | 1D single cell |
| `edge-shape-1x1` | 2D 1×1 |
| `edge-shape-1x5` | 2D one row |
| `edge-shape-5x1` | 2D one column |
| `edge-shape-2x2` | 2D smaller than the Moore radius |
| `edge-radius2` | Life with Moore radius 2 on `[6,6]` |
| `edge-background-dead` | Life, `dead` boundary, `background=1` |
| `edge-background-totalistic` | totalistic, `dead` boundary, `background=1` |

Purpose: grids where the neighbourhood wraps or clamps onto the cell itself,
and non-zero background handling.

### 2.7 `expression-*` — 14 cases (two-way)

`expr-n`, `expr-t`, `expr-g`, `expr-coords`, `expr-z`, `expr-constants`,
`expr-and-or-not`, `expr-divzero`, `expr-periodic`, `expr-seq`, `expr-rand`,
`expr-r-sync`, `expr-r-seq`, `expr-r-random`.

Purpose: bindings, constants, boolean operators, division by zero, periodic
boundary, immediate-visibility modes, and PRNG access. No independent oracle
exists; see the gap analysis.

### 2.8 `prng-*` — 3 cases

`forest_fire`, `epidemic_sir`, `vegetation`, shape `[8,8]`, 6 generations,
seed 811.

Purpose: full-grid draw consumption (2n, 2n, 3n) over multiple generations.
Complemented by direct unit tests in `python/tests/test_parity.py` and the
existing `shared/fixtures/rng_consumption.json` gate.

## 3. Distribution

| Dimension | Value | Cases |
|---|---|---:|
| Dimension | 1D / 2D / 3D | 7 / 104 / 4 |
| Update | synchronous / sequential / random | 79 / 18 / 18 |
| Boundary | dead / periodic / reflective / clamp | 57 / 42 / 8 / 8 |
| dtype | int32 / float32 | 106 / 9 |
| Evidence | three-way / two-way | 101 / 14 |

Counts are generated from `shared/parity/cases.json` and repeated in
`PARITY_MATRIX.json`; if they disagree, regenerate the matrix.

## 4. Known pre-fix failures covered by this catalogue

| Case(s) | Pre-fix symptom | Now |
|---|---|---|
| `update-game_of_life-periodic-sequential`, `update-game_of_life-periodic-random` | Python halo stale; cell `[0,7]` gen 0 Python 0 vs 1 | exact |
| `update-totalistic_demo-periodic-*`, `update-cyclic-periodic-*`, `update-majority-periodic-*`, `update-rock_paper_scissors-periodic-*` | same class | exact |
| `update-epidemic_sir-*`, `update-vegetation-*`, `update-forest_fire-*` | lazy draws vs pre-drawn arrays; Python/TS also disagreed on vegetation order | exact |
| `expr-constants` | Python 0-d broadcast crash | exact (two-way) |

## 5. Non-goals of this catalogue

- It does not cover initialisation modes; see `shared/fixtures/initialization.json`.
- It does not cover history/reset/step_back or serialization.
- It does not assert rejection of unsupported configurations.
- It does not test rendering.
